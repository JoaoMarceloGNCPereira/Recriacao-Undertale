"""Inspetor visual de leitura. F3 liga/desliga; não edita objetos do jogo."""

import pygame

from ui import theme


class DebugInspector:
    """Lê regiões visíveis e desenha um overlay, sem editar atributos dos objetos."""

    def __init__(self):
        self.enabled = False
        self.regions = []
        self.hovered = None
        self.tooltip_rect = None

    def add(self, name, rect, attributes):
        """Registra uma região de inspeção com cópia do retângulo e dados simples."""
        self.regions.append(
            {"name": name, "rect": pygame.Rect(rect), "attributes": attributes}
        )

    def collect(self, screen):
        """Lê os componentes atuais, sem percorrer clientes de API ou dados privados."""
        self.regions.clear()
        if hasattr(screen, "debug_regions"):
            for name, rect, attributes in screen.debug_regions():
                self.add(name, rect, attributes)
            return
        layout = screen.layout
        data = screen.controller
        self.add(
            "Enemy area",
            layout.enemy_rect,
            {
                "enemy_name": data.enemy_name,
                "current_hp": data.enemy.current_hp,
                "max_hp": data.enemy.max_hp,
                "act_score": data.act_score,
                "act_convinced": data.act_convinced,
                "content": "Enemy sprite + name",
            },
        )
        self.add(
            "Enemy sprite",
            screen.enemy_frame,
            {
                "file": screen.enemy_sprite.filename,
                "loaded": screen.enemy_sprite.image is not None,
            },
        )
        self.add(
            "Player status",
            layout.status_rect,
            {
                "name": data.player_name,
                "level": data.level,
                "current_hp": data.player.current_hp,
                "max_hp": data.player.max_hp,
                "strength_bonus": data.player.strength_bonus,
                "defense_bonus": data.player.defense_bonus,
            },
        )
        self.add(
            "Menu Panel (invisible border)",
            layout.menu_panel.rect,
            {
                "padding": layout.menu_panel.padding,
                "border_width": layout.menu_panel.border_width,
                "children": "FIGHT, ACT, ITEM, MERCY",
                "state": data.state.name,
            },
        )
        for index, button in enumerate(screen.menu.buttons):
            self.add(
                "Button / " + button.label,
                button.rect,
                {
                    "label": button.label,
                    "selected": index == screen.menu.selected_index,
                    "border_width": button.panel.border_width,
                    "padding": button.panel.padding,
                    "font_size": 26,
                    "content": button.label,
                    "flash_time": round(button.flash_time, 2),
                    "mercy_available": (
                        data.mercy_available if button.label == "MERCY" else False
                    ),
                },
            )

        if data.state.name == "ENEMY_ATTACK":
            for name, rect, attributes in screen.defense_view.debug_regions():
                self.add(name, rect, attributes)
            return
        if data.state.name in ("PLAYER_ATTACK", "ATTACK_RESULT"):
            for name, rect, attributes in screen.attack_view.debug_regions():
                self.add(name, rect, attributes)
            return

        inventory_open = data.state.name == "ITEM_MENU"
        panel = (
            layout.inventory_panel
            if inventory_open
            else (layout.act_panel if screen.act_open else layout.dialogue_panel)
        )
        self.add(
            "Inventory Panel" if inventory_open else "Dialogue Panel",
            panel.rect,
            {
                "padding": panel.padding,
                "border_width": panel.border_width,
                "content_rect": tuple(panel.content_rect),
                "children": (
                    "InventoryView"
                    if inventory_open
                    else ("TextBox + TextInput" if screen.act_open else "TextBox")
                ),
            },
        )
        if inventory_open:
            view = screen.inventory
            self.add(
                "InventoryView",
                view.rect,
                {
                    "items": len(data.backpack.items),
                    "page": view.page_index + 1,
                    "rows_per_page": view.rows_per_page,
                    "selected_index": view.selected_index,
                    "flash_time": round(view.flash_time, 2),
                },
            )
            start = view.page_index * view.rows_per_page
            for row, item in enumerate(
                data.backpack.items[start : start + view.rows_per_page]
            ):
                # Os itens guardam somente atributos simples: nome, quantidade, stats etc.
                attributes = dict(vars(item))
                attributes["equipped"] = data.backpack.equipped_weapon is item
                self.add(
                    type(item).__name__ + " / " + item.name,
                    view.row_rects[row],
                    attributes,
                )
            if view.page_index > 0:
                self.add(
                    "Previous inventory page",
                    view.previous_rect,
                    {"action": "previous page"},
                )
            if start + view.rows_per_page < len(data.backpack.items):
                self.add("Next inventory page", view.next_rect, {"action": "next page"})
        else:
            box = screen.dialogue
            self.add(
                "TextBox",
                box.rect,
                {
                    "font_height": box.font.get_height(),
                    "line_height": box.line_height,
                    "word_spacing": theme.WORD_SPACING,
                    "page": box.page_index + 1,
                    "pages": len(box.pages),
                    "lines_per_page": box.lines_per_page,
                    "characters_per_second": box.characters_per_second,
                    "visible_characters": int(box.visible_characters),
                    "text": box.page_text,
                },
            )
            if box.page_index > 0:
                self.add(
                    "Previous text page", box.previous_rect, {"action": "previous page"}
                )
            if box.page_complete and box.has_next_page:
                self.add("Next text page", box.next_rect, {"action": "next page"})
            if screen.act_open:
                field = screen.text_input
                self.add(
                    "TextInput",
                    field.rect,
                    {
                        "text": field.text,
                        "length": len(field.text),
                        "max_length": field.max_length,
                        "font_height": field.font.get_height(),
                        "enabled": data.state.name == "ACT_INPUT",
                    },
                )

    def find_at(self, position):
        """Encontra regiões sob o cursor, priorizando a menor para explicar seu conteúdo."""
        if position is None:
            return []
        return sorted(
            (
                region
                for region in self.regions
                if region["rect"].collidepoint(position)
            ),
            key=lambda region: region["rect"].width * region["rect"].height,
        )

    def _place_tooltip(self, size, position, target, bounds):
        """Mantém a caixa dentro da tela e minimiza a sobreposição ao objeto."""
        width, height = size
        x, y = position
        positions = [
            (x + 16, target.bottom + 8),
            (x + 16, target.top - height - 8),
            (target.right + 8, y + 16),
            (target.left - width - 8, y + 16),
        ]
        candidates = [
            pygame.Rect(point, size).clamp(bounds.inflate(-8, -8))
            for point in positions
        ]
        # Prefere uma caixa fora do objeto. Se não couber, cobre a menor área possível.
        return min(
            candidates,
            key=lambda rect: (
                rect.collidepoint(position),
                rect.clip(target).width * rect.clip(target).height,
            ),
        )

    def draw(self, surface, position, fonts):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        self.hovered = None
        self.tooltip_rect = None
        if not self.enabled:
            return
        color = (0, 220, 255)
        font = fonts.get_font(11)
        badge = font.render(
            "F3: SAIR | INSPECAO + TESTES NOS BOTOES LATERAIS", False, color
        )
        pygame.draw.rect(surface, theme.BLACK, (28, 3, 580, 20))
        surface.blit(badge, (32, 4))
        matches = self.find_at(position)
        for region in matches:
            pygame.draw.rect(surface, color, region["rect"], 1)
        if not matches:
            return
        self.hovered = matches[0]
        target = self.hovered
        pygame.draw.rect(surface, theme.YELLOW, target["rect"], 2)
        lines = [target["name"], "rect: " + str(tuple(target["rect"]))]
        lines += [f"{key}: {value}" for key, value in target["attributes"].items()]
        if len(matches) > 1:
            lines.append("inside: " + matches[-1]["name"])
        # Uma linha por atributo; strings longas são abreviadas, sem alterar o dado.
        labels = []
        for line in lines:
            line = line.replace("\n", " / ")
            if font.size(line)[0] > 324:
                while line and font.size(line + "...")[0] > 324:
                    line = line[:-1]
                line += "..."
            labels.append(font.render(line, False, theme.WHITE))
        line_height = font.get_linesize()
        width = max(label.get_width() for label in labels) + 16
        height = len(labels) * line_height + 16
        self.tooltip_rect = self._place_tooltip(
            (width, height), position, target["rect"], surface.get_rect()
        )
        pygame.draw.rect(surface, (18, 18, 18), self.tooltip_rect)
        pygame.draw.rect(surface, color, self.tooltip_rect, 1)
        for index, label in enumerate(labels):
            surface.blit(
                label,
                (
                    self.tooltip_rect.x + 8,
                    self.tooltip_rect.y + 8 + index * line_height,
                ),
            )
