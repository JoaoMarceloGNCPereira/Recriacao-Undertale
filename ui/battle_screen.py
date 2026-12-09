"""Compõe a tela usando layout, painéis, fontes e o menu reutilizável."""

import pygame

from battle.state import BattleState
from ui import theme
from ui.layout import BattleLayout
from ui.menu import ActionMenu
from ui.text_box import TextBox
from ui.text_input import TextInput
from ui.inventory_view import InventoryView
from audio.sound_effects import SoundEffects
from ui.attack_view import AttackView
from ui.defense_view import DefenseView
from ui.enemy_sprite import EnemySprite


class BattleScreen:
    """Interface única dos encontros. Encaminha eventos, sem executar rede ou dano."""

    def __init__(self, controller, sounds=None):
        self.controller = controller
        self.layout = BattleLayout()
        self.fonts = theme.FontCache()
        self.enemy_sprite = EnemySprite(controller.enemy_theme)
        self.menu = ActionMenu(self.layout.button_rects)
        self.attack_view = AttackView(self.layout.attack_panel, self.fonts)
        self.defense_view = DefenseView(self.fonts)
        self.menu_dialogue = TextBox(
            self.layout.dialogue_panel.content_rect,
            self.fonts.get_font(20),
            self.fonts.get_font(11),
        )
        self.act_dialogue = TextBox(
            self.layout.act_dialogue_rect,
            self.fonts.get_font(20),
            self.fonts.get_font(11),
        )
        self.text_input = TextInput(self.layout.act_input_rect, self.fonts.get_font(18))
        self.inventory = InventoryView(
            self.layout.inventory_panel.content_rect, self.fonts
        )
        self.waiting_time = 0
        self.sounds = sounds if sounds is not None else SoundEffects()
        self._refresh_dialogue()

    @property
    def act_open(self):
        """Indica se o conteúdo central pertence à conversa ACT."""
        return self.controller.action == "ACT"

    @property
    def dialogue(self):
        """Seleciona a caixa de texto do ACT ou do menu geral."""
        return self.act_dialogue if self.act_open else self.menu_dialogue

    def _refresh_dialogue(self):
        """Copia o texto do estado atual para a caixa correta e ajusta o foco."""
        self.dialogue.set_text(
            "\n".join(self.controller.dialogue_lines),
            animate=self.controller.state
            in (
                BattleState.ACT_RESPONSE,
                BattleState.VICTORY,
            ),
        )
        if (
            self.controller.state == BattleState.PLAYER_ATTACK
            and self.attack_view.attack is None
        ):
            self.attack_view.start(self.controller.backpack.attack_type)
        self.set_input_focus()
        if (
            self.controller.state == BattleState.ENEMY_ATTACK
            and self.defense_view.round is None
        ):
            self.defense_view.start(self.controller)

    def set_input_focus(self, allowed=True):
        """Ativa TEXTINPUT somente no ACT; o inspetor pode suspender esse foco."""
        if allowed and self.controller.state == BattleState.ACT_INPUT:
            pygame.key.start_text_input()
            pygame.key.set_repeat(400, 35)
        else:
            pygame.key.stop_text_input()
            pygame.key.set_repeat()

    def _return_to_menu(self):
        """Respeita cancelamento e leitura obrigatória antes de delegar às regras."""
        if self.controller.state in (
            BattleState.VICTORY,
            BattleState.DEFEAT,
            BattleState.ENEMY_ATTACK,
        ):
            return
        if self.controller.state == BattleState.ATTACK_RESULT:
            self._finish_attack_reading()
            return
        if (
            self.controller.state == BattleState.PLAYER_ATTACK
            and not self.attack_view.can_cancel
        ):
            return
        self.controller.return_to_menu()
        self.attack_view.clear()
        self._refresh_dialogue()

    def _finish_attack_reading(self):
        """Conclui o resultado após o atraso mínimo e apresenta o próximo estado."""
        if not self.attack_view.can_finish:
            return
        self.controller.finish_attack_result()
        self.attack_view.clear()
        self._refresh_dialogue()

    def release_controls(self):
        """Evita movimento preso quando o foco muda antes de receber KEYUP."""
        if self.attack_view.attack is not None:
            self.attack_view.attack.release_controls()
        if self.defense_view.round is not None:
            self.defense_view.round.heart.keys.clear()

    def _handle_attack_input(self, event, mouse_position):
        """Encaminha confirmação à arma ou à leitura, conforme o estado."""
        if self.controller.state == BattleState.PLAYER_ATTACK:
            self.attack_view.attack.handle_event(event, mouse_position)
            return
        key = event.type == pygame.KEYDOWN and event.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        )
        click = (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and mouse_position is not None
            and self.layout.attack_panel.rect.collidepoint(mouse_position)
        )
        if key or click:
            self._finish_attack_reading()

    def _advance_reading(self):
        """Completa a página ou resolve a última leitura antes da próxima ação."""
        if self.dialogue.advance_or_complete_page():
            if self.controller.state == BattleState.ACT_RESPONSE:
                if not self.controller.act_error:
                    self.text_input.clear()
                self.controller.finish_act_reading()
                self._refresh_dialogue()
            else:
                self._return_to_menu()

    def handle_event(self, event, mouse_position=None):
        """Encaminha a entrada apenas ao componente que pertence ao estado ativo."""
        if (
            event.type == pygame.KEYDOWN
            and getattr(event, "repeat", False)
            and event.key in (pygame.K_RETURN, pygame.K_SPACE)
        ):
            return
        back_key = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        back_click = (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 3
            and mouse_position is not None
        )
        if self.controller.state == BattleState.ENEMY_ATTACK:
            self.defense_view.round.heart.handle_event(event)
        elif back_key or back_click:
            self._return_to_menu()
        elif self.controller.state in (
            BattleState.PLAYER_ATTACK,
            BattleState.ATTACK_RESULT,
        ):
            self._handle_attack_input(event, mouse_position)
        elif self.controller.state == BattleState.ACT_INPUT:
            self._handle_act_input(event)
        elif self.controller.state == BattleState.ACT_WAITING:
            return  # A janela continua recebendo eventos, mas não envia duas mensagens.
        elif self.controller.state == BattleState.ITEM_MENU:
            self._handle_inventory_input(event, mouse_position)
        elif self.controller.state == BattleState.MERCY_MENU:
            self._handle_mercy_input(event, mouse_position)
        elif self.controller.state == BattleState.PLAYER_MENU:
            self._handle_action_menu_input(event, mouse_position)
        else:
            self._handle_reading_input(event, mouse_position)

    def _handle_act_input(self, event):
        """Obtém o texto e inicia no máximo uma requisição à IA."""
        message = self.text_input.handle_event(event)
        if message and self.controller.send_act(message):
            self._refresh_dialogue()

    def _handle_inventory_input(self, event, mouse_position):
        """Executa a escolha da mochila e apresenta aviso, destaque e som."""
        selected_index = self.inventory.handle_event(
            event, self.controller.backpack, mouse_position
        )
        if selected_index is None:
            return
        # Guarda a referência antes de consumir: a última unidade pode sair da lista.
        item = self.controller.backpack.items[selected_index]
        self.inventory.notice = self.controller.use_inventory_item(selected_index)
        success = self.controller.item_action_succeeded
        self.inventory.flash(item, success)
        self.sounds.play("success" if success else "error")
        self.inventory.keep_selection_in_bounds(self.controller.backpack)

    def _handle_mercy_input(self, event, mouse_position):
        """Confirma a rendição disponível; só abrir o menu não encerra a luta."""
        confirm_key = event.type == pygame.KEYDOWN and event.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        )
        confirm_click = (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and mouse_position is not None
            and self.dialogue.rect.collidepoint(mouse_position)
        )
        if not (confirm_key or confirm_click):
            return
        if self.controller.spare_enemy():
            self.sounds.play("success")
            self.menu.button_for_action("MERCY").flash()
            self._refresh_dialogue()
        else:
            self.sounds.play("error")

    def _handle_action_menu_input(self, event, mouse_position):
        """Envia a opção às regras e atualiza o conteúdo central."""
        action = self.menu.handle_event(event, mouse_position)
        if action:
            self.menu.button_for_action(action).flash()
            self.sounds.play("confirm")
            self.controller.select_action(action)
            self.inventory.notice = ""
            self._refresh_dialogue()

    def _handle_reading_input(self, event, mouse_position):
        """Trata releitura, avanço e cliques válidos dentro do painel."""
        if event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
            if event.key == pygame.K_LEFT:
                self.dialogue.previous_page()
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                self._advance_reading()
        elif (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and mouse_position is not None
            and self.dialogue.rect.collidepoint(mouse_position)
        ):
            if (
                self.dialogue.page_index > 0
                and self.dialogue.previous_rect.collidepoint(mouse_position)
            ):
                self.dialogue.previous_page()
            else:
                self._advance_reading()

    def update(self, dt):
        """Atualiza timers e recolhe respostas prontas sem esperar a rede."""
        self.menu.update(dt)
        if self.controller.state == BattleState.ENEMY_ATTACK:
            self._update_defense(dt)
        if self.controller.state in (
            BattleState.PLAYER_ATTACK,
            BattleState.ATTACK_RESULT,
        ):
            self._update_player_attack(dt)
        self.inventory.update(dt)
        if self.controller.update():
            self._refresh_dialogue()
        self.dialogue.update(dt)
        self.text_input.update(dt)
        self.waiting_time += dt

    def _receive_defense_hit(self, damage):
        """Encaminha dano ao controlador; devolve se a sessão pode continuar."""
        alive = self.controller.receive_enemy_hit(damage)
        self.sounds.play("error")
        return alive

    def _update_defense(self, dt):
        """Avança coração/projéteis e volta ao diálogo após término ou derrota."""
        if self.defense_view.round is None:
            self.defense_view.start(self.controller)
        self.defense_view.round.update(dt, self._receive_defense_hit)
        if self.defense_view.round.finished:
            self.controller.finish_defense()
            self.defense_view.round = None
            self._refresh_dialogue()

    def _update_player_attack(self, dt):
        """Entrega a precisão pronta às regras e toca o feedback só no primeiro resultado."""
        result = self.attack_view.update(dt)
        if result is not None and self.controller.resolve_attack(result):
            self.sounds.play(
                "success" if self.controller.attack_damage > 0 else "error"
            )
            self._refresh_dialogue()

    def _text(self, surface, text, position, size=22, color=theme.WHITE):
        """Desenha um rótulo com uma fonte reutilizada do cache."""
        surface.blit(self.fonts.get_font(size).render(text, False, color), position)

    def _draw_enemy(self, surface):
        """Encaixa a figura e apresenta os dados complementares da ação atual."""
        area = self.layout.enemy_rect
        frame = pygame.Rect(0, 0, 460, 164)
        frame.center = (area.centerx, area.centery - 4)
        if self.act_open or self.controller.state in (
            BattleState.ITEM_MENU,
            BattleState.PLAYER_ATTACK,
            BattleState.ATTACK_RESULT,
            BattleState.ENEMY_ATTACK,
        ):
            frame.size = (440, 112)
            frame.center = (area.centerx, 104)
        self.enemy_frame = self.enemy_sprite.draw(surface, frame)
        label = self.fonts.get_font(18).render(
            self.controller.enemy_name, False, theme.WHITE
        )
        surface.blit(label, label.get_rect(midtop=(area.centerx, frame.bottom + 8)))
        if self.act_open:
            progress = f"CONVENCIMENTO: {self.controller.act_score}%"
            if self.controller.act_convinced:
                progress += " - ACEITOU PARAR"
            self._text(surface, progress, (48, 190), size=11, color=theme.YELLOW)
        elif self.controller.state == BattleState.ITEM_MENU:
            weapon = self.controller.backpack.equipped_weapon
            name = weapon.name if weapon else "SEM ARMA (ESPADA PADRAO)"
            player = self.controller.player
            self._text(
                surface,
                f"ARMA: {name} | FOR +{player.strength_bonus} DEF +{player.defense_bonus}",
                (48, 190),
                size=11,
                color=theme.MUTED,
            )
        elif self.controller.state in (
            BattleState.PLAYER_ATTACK,
            BattleState.ATTACK_RESULT,
        ):
            enemy = self.controller.enemy
            self._text(
                surface,
                f"INIMIGO HP: {enemy.current_hp} / {enemy.max_hp}",
                (48, 190),
                size=11,
                color=theme.YELLOW,
            )

    def _draw_dialogue(self, surface):
        """Escolhe o conteúdo central: defesa, arma, mochila ou texto."""
        if self.controller.state == BattleState.ENEMY_ATTACK:
            self.defense_view.draw(surface)
            return
        if self.controller.state in (
            BattleState.PLAYER_ATTACK,
            BattleState.ATTACK_RESULT,
        ):
            self.attack_view.draw(surface, self.controller.attack_damage)
            return
        if self.controller.state == BattleState.ITEM_MENU:
            self.layout.inventory_panel.draw(surface)
            self.inventory.draw(surface, self.controller.backpack)
            return
        panel = self.layout.act_panel if self.act_open else self.layout.dialogue_panel
        panel.draw(surface)
        footer_hint = None
        if self.controller.state == BattleState.MERCY_MENU:
            footer_hint = (
                "ENTER: POUPAR | ESC / DIREITO: VOLTAR"
                if self.controller.mercy_available
                else "ESC / DIREITO: VOLTAR"
            )
        elif (
            self.controller.state == BattleState.VICTORY and self.dialogue.page_complete
        ):
            footer_hint = "ESC / DIREITO: ESCOLHER OUTRO INIMIGO"
        if self.controller.state == BattleState.ACT_INPUT:
            footer_hint = f"ENTER: ENVIAR | {len(self.text_input.text)}/{self.text_input.max_length} CARACTERES"
        elif self.controller.state == BattleState.ACT_WAITING:
            footer_hint = "AGUARDANDO" + "." * (int(self.waiting_time * 2) % 4)
        elif (
            self.controller.state == BattleState.ACT_RESPONSE
            and self.dialogue.page_complete
            and not self.dialogue.has_next_page
        ):
            footer_hint = (
                "ENTER: DIGITAR | ESC / DIREITO: VOLTAR"
                if self.controller.act_error or self.controller.mercy_available
                else "ENTER / ESC: INICIAR DEFESA"
            )
        self.dialogue.draw(
            surface,
            menu_active=self.controller.state == BattleState.PLAYER_MENU,
            footer_hint=footer_hint,
        )
        if self.act_open:
            self.text_input.draw(
                surface, enabled=self.controller.state == BattleState.ACT_INPUT
            )

    def _draw_status(self, surface):
        """Mostra HP e status sem modificar os dados do jogador."""
        data = self.controller
        area = self.layout.status_rect
        self._text(surface, data.player_name, (area.x, area.y), size=20)
        self._text(surface, f"LV {data.level}", (area.x + 122, area.y), size=20)
        self._text(surface, "HP", (area.x + 236, area.y + 2), size=16)
        bar = pygame.Rect(area.x + 270, area.y, 64, 20)
        pygame.draw.rect(surface, theme.RED, bar)
        ratio = max(0, min(1, data.player.current_hp / max(1, data.player.max_hp)))
        pygame.draw.rect(
            surface, theme.YELLOW, (bar.x, bar.y, round(bar.width * ratio), bar.height)
        )
        self._text(
            surface,
            f"{data.player.current_hp} / {data.player.max_hp}",
            (bar.right + 14, area.y),
            size=20,
        )

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        surface.fill(theme.BLACK)
        if self.controller.state == BattleState.DEFEAT:
            heading = "DERROTA | ESC / DIREITO: ESCOLHER OUTRO INIMIGO"
        elif self.controller.state == BattleState.ENEMY_ATTACK:
            heading = "DEFENDA-SE! | F3: PAUSAR E INSPECIONAR"
        elif self.controller.state == BattleState.VICTORY:
            heading = (
                "VITORIA POR COMBATE - BATALHA ENCERRADA"
                if self.controller.victory_reason == "defeated"
                else "VITORIA PACIFICA - BATALHA ENCERRADA"
            )
        elif self.controller.state in (
            BattleState.PLAYER_ATTACK,
            BattleState.ATTACK_RESULT,
        ):
            heading = (
                "FIGHT | ESC / DIREITO: CANCELAR ANTES DO DISPARO | F3: INSPECIONAR"
            )
        else:
            heading = (
                "SETAS: SELECIONAR   ENTER: CONFIRMAR   ESC / MOUSE DIREITO: VOLTAR"
            )
        self._text(surface, heading, (32, 7), size=12, color=theme.MUTED)
        self._draw_enemy(surface)
        self._draw_dialogue(surface)
        self._draw_status(surface)
        self.layout.menu_panel.draw(surface)
        self.menu.draw(
            surface, self.fonts, mercy_available=self.controller.mercy_available
        )
