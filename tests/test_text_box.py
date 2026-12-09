"""Verifica leitura completa, limites do painel e avanço sem bloquear o jogo."""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from ui.text_box import TextBox
from ui.theme import FontCache
from ui.theme import measure_text, WORD_SPACING


class TextBoxTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.font.init()
        cls.fonts = FontCache()

    def make_box(self, text):
        box = TextBox(
            (0, 0, 280, 108), self.fonts.get_font(20), self.fonts.get_font(11)
        )
        box.set_text(text)
        return box

    def test_long_dialogue_fits_and_preserves_all_words(self):
        text = "Uma conversa com ação, coração e atenção. " * 20
        box = self.make_box(text)
        self.assertGreater(len(box.pages), 1)
        self.assertEqual(" ".join(text.split()), " ".join(" ".join(box.pages).split()))
        for page in box.pages:
            lines = page.split("\n")
            self.assertLessEqual(len(lines), box.lines_per_page)
            self.assertTrue(
                all(measure_text(box.font, line) <= box.rect.width for line in lines)
            )
        self.assertLessEqual(
            box.lines_per_page * box.line_height, box.rect.height - box.footer_height
        )

    def test_word_longer_than_panel_is_split_without_losing_characters(self):
        text = "W" * 150
        box = self.make_box(text)
        self.assertEqual("".join(box.pages).replace("\n", ""), text)
        for page in box.pages:
            self.assertTrue(
                all(
                    box.font.size(line)[0] <= box.rect.width
                    for line in page.split("\n")
                )
            )

    def test_newlines_and_empty_text_are_supported(self):
        box = self.make_box("Ola\n\nMundo")
        self.assertEqual("\n".join(box.pages), "Ola\n\nMundo")
        box.set_text("")
        self.assertTrue(box.page_complete)
        self.assertTrue(box.advance_or_complete_page())

    def test_typing_speed_depends_on_time_not_frames(self):
        one_frame = self.make_box("Palavras para testar a velocidade. " * 5)
        many_frames = self.make_box("Palavras para testar a velocidade. " * 5)
        one_frame.update(0.25)
        for _ in range(10):
            many_frames.update(0.025)
        self.assertAlmostEqual(
            one_frame.visible_characters, many_frames.visible_characters
        )
        self.assertFalse(one_frame.page_complete)
        one_frame.update(100)
        self.assertEqual(one_frame.visible_characters, len(one_frame.page_text))

    def test_confirm_reveals_then_advances_and_can_reread(self):
        box = self.make_box("Uma resposta longa para testar varias paginas. " * 10)
        self.assertFalse(box.advance_or_complete_page())
        self.assertEqual(box.page_index, 0)
        self.assertTrue(box.page_complete)
        first_page = box.page_text
        self.assertFalse(box.advance_or_complete_page())
        self.assertEqual(box.page_index, 1)
        self.assertFalse(box.page_complete)
        box.previous_page()
        self.assertEqual(box.page_text, first_page)
        self.assertTrue(box.page_complete)
        for _ in range(len(box.pages) * 2):
            if box.advance_or_complete_page():
                break
        self.assertFalse(box.has_next_page)
        self.assertTrue(box.page_complete)
        self.assertTrue(box.advance_or_complete_page())

    def test_draw_restores_parent_clipping(self):
        box = self.make_box("Teste de desenho")
        surface = pygame.Surface((640, 480))
        parent_clip = pygame.Rect(10, 10, 300, 200)
        surface.set_clip(parent_clip)
        box.draw(surface)
        self.assertEqual(surface.get_clip(), parent_clip)

    def test_extra_word_spacing_is_included_in_measurement(self):
        font = self.fonts.get_font(20)
        self.assertEqual(
            measure_text(font, "ola mundo"),
            font.size("ola")[0]
            + font.size(" ")[0]
            + WORD_SPACING
            + font.size("mundo")[0],
        )


if __name__ == "__main__":
    unittest.main()
