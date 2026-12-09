"""Conversa gráfica com inimigo falso: teste determinístico, sem rede e sem chave."""

import os
import sys
import unittest
from pathlib import Path
from threading import Event
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from battle.act_conversation import ActConversation
from battle.controller import BattleState
from game import GameApp
from ui.text_input import TextInput
from ui.theme import FontCache


class FakeEnemy:
    def __init__(self):
        self.messages = []
        self.release = Event()
        self.release.set()
        self.error = None

    def try_to_convince(self, message, current_hp=None, max_hp=None):
        self.messages.append(message)
        if not self.release.wait(timeout=2):
            raise TimeoutError("O teste nao liberou a resposta.")
        if self.error:
            raise RuntimeError(self.error)
        return (
            "Podemos conversar com calma e encontrar uma saida pacifica. " * 8,
            45,
            True,
        )


class ActFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.enemy = FakeEnemy()
        self.chat = ActConversation(enemy_factory=lambda: self.enemy)
        self.app = GameApp(act_conversation=self.chat, start_scene="battle")
        self.key(pygame.K_RIGHT)
        self.key(pygame.K_RETURN)

    def tearDown(self):
        self.enemy.release.set()
        if hasattr(self.chat, "_worker"):
            self.chat._worker.join(timeout=1)

    def key(self, key):
        self.app.process_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def type_text(self, text):
        self.app.process_event(pygame.event.Event(pygame.TEXTINPUT, text=text))

    def receive(self):
        self.chat._worker.join(timeout=1)
        self.assertFalse(self.chat._worker.is_alive())
        self.app.update(0.01)

    def finish_reading(self):
        for _ in range(len(self.app.battle_screen.dialogue.pages) * 2 + 1):
            if self.app.controller.state == BattleState.ACT_INPUT:
                break
            self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.ACT_INPUT)

    def test_typing_accents_spaces_backspace_and_empty_submit(self):
        self.key(pygame.K_RETURN)
        self.assertFalse(self.chat.busy)
        self.type_text("ação e coração!")
        self.key(pygame.K_BACKSPACE)
        self.key(pygame.K_SPACE)  # KEYDOWN não duplica o texto de TEXTINPUT.
        self.assertEqual(self.app.battle_screen.text_input.text, "ação e coração")
        self.assertEqual(self.app.controller.state, BattleState.ACT_INPUT)

    def test_one_request_while_waiting_then_read_and_talk_again(self):
        self.enemy.release.clear()
        self.type_text("Podemos conversar?")
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.ACT_WAITING)
        self.key(pygame.K_RETURN)
        self.type_text("Nao deve entrar no campo bloqueado")
        self.assertFalse(self.chat.send_message("Duplicada"))
        self.assertEqual(self.app.battle_screen.text_input.text, "Podemos conversar?")
        self.app.update(0.1)
        self.app.draw()  # Deve continuar desenhando antes de a rede terminar.
        self.enemy.release.set()
        self.receive()
        self.assertEqual(self.enemy.messages, ["Podemos conversar?"])
        self.assertEqual(self.app.controller.state, BattleState.ACT_RESPONSE)
        self.assertEqual(self.app.controller.act_score, 45)
        self.assertTrue(self.app.controller.act_convinced)
        self.assertGreater(len(self.app.battle_screen.dialogue.pages), 1)
        self.finish_reading()
        self.assertEqual(self.app.battle_screen.text_input.text, "")
        self.type_text("Obrigado!")
        self.key(pygame.K_RETURN)
        self.receive()
        self.assertEqual(self.enemy.messages, ["Podemos conversar?", "Obrigado!"])

    def test_leaving_while_waiting_keeps_reply_without_forcing_menu_change(self):
        self.enemy.release.clear()
        self.type_text("Ola")
        self.key(pygame.K_RETURN)
        self.key(pygame.K_ESCAPE)
        self.enemy.release.set()
        self.receive()
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)
        self.assertIn("MERCY", self.app.battle_screen.dialogue.page_text)
        self.key(pygame.K_RETURN)  # ACT continua selecionado.
        self.assertEqual(self.app.controller.state, BattleState.ACT_RESPONSE)
        self.assertEqual(self.enemy.messages, ["Ola"])

    def test_error_can_be_read_and_retried_without_exposing_key(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "fake-private-key"}):
            self.enemy.error = "Falhou usando fake-private-key"
            self.type_text("Oi")
            self.key(pygame.K_RETURN)
            self.receive()
            self.assertTrue(self.app.controller.act_error)
            self.assertNotIn("fake-private-key", self.app.controller.act_text)
            self.finish_reading()
            self.assertEqual(self.app.battle_screen.text_input.text, "Oi")
            self.enemy.error = None
            self.key(pygame.K_RETURN)
            self.receive()
            self.assertFalse(self.app.controller.act_error)

    def test_draft_survives_right_click_and_reentering_act(self):
        self.type_text("Mensagem ainda nao enviada")
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(400, 400), button=3)
        )
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)
        self.key(pygame.K_RETURN)
        self.assertEqual(
            self.app.battle_screen.text_input.text, "Mensagem ainda nao enviada"
        )

    def test_input_has_length_limit_and_drawing_does_not_change_draft(self):
        field = TextInput((0, 0, 180, 32), FontCache().get_font(18), max_length=300)
        field.handle_event(pygame.event.Event(pygame.TEXTINPUT, text="x" * 400 + "\n"))
        self.assertEqual(len(field.text), 300)
        surface = pygame.Surface((640, 480))
        clip = surface.get_clip()
        field.draw(surface)
        self.assertEqual(len(field.text), 300)
        self.assertEqual(surface.get_clip(), clip)

    def test_act_regions_fit_and_render_after_resizing(self):
        layout = self.app.battle_screen.layout
        self.assertTrue(
            layout.act_panel.content_rect.contains(layout.act_dialogue_rect)
        )
        self.assertTrue(layout.act_panel.content_rect.contains(layout.act_input_rect))
        self.assertLess(layout.act_dialogue_rect.bottom, layout.act_input_rect.top)
        for size in ((640, 480), (1280, 720), (800, 900)):
            self.app.window = pygame.display.set_mode(size, pygame.RESIZABLE)
            self.app.draw()
        self.assertEqual(self.app.controller.state, BattleState.ACT_INPUT)

    def test_act_reply_unlocks_mercy_and_can_finish_battle(self):
        self.type_text("Podemos parar de lutar?")
        self.key(pygame.K_RETURN)
        self.receive()
        self.assertTrue(self.app.controller.mercy_available)
        self.key(pygame.K_ESCAPE)
        self.app.battle_screen.menu.selected_index = 3
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.MERCY_MENU)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.VICTORY)

    def test_failure_after_acceptance_does_not_take_mercy_away(self):
        self.type_text("Paz?")
        self.key(pygame.K_RETURN)
        self.receive()
        self.finish_reading()
        self.enemy.error = "Falha de rede"
        self.type_text("Obrigado")
        self.key(pygame.K_RETURN)
        self.receive()
        self.assertTrue(self.app.controller.act_error)
        self.assertTrue(self.app.controller.mercy_available)

    def test_late_reply_does_not_reopen_a_battle_finished_by_mercy(self):
        self.type_text("Paz?")
        self.key(pygame.K_RETURN)
        self.receive()
        self.finish_reading()
        self.enemy.release.clear()
        self.type_text("Mais uma mensagem")
        self.key(pygame.K_RETURN)
        self.key(pygame.K_ESCAPE)
        self.app.battle_screen.menu.selected_index = 3
        self.key(pygame.K_RETURN)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.VICTORY)
        self.enemy.release.set()
        self.receive()
        self.assertEqual(self.app.controller.state, BattleState.VICTORY)


if __name__ == "__main__":
    unittest.main()
