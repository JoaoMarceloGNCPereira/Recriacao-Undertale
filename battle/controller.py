"""Estado da prévia visual, separado do desenho e sem dependência de IA."""
from enum import Enum, auto


class BattleState(Enum):
    PLAYER_MENU = auto()
    ACTION_PREVIEW = auto()


class BattleController:
    # Dados de demonstração até a integração das entidades nas próximas etapas.
    def __init__(self):
        self.state = BattleState.PLAYER_MENU
        self.enemy_name = "FROGGIT"
        self.player_name = "PLAYER"
        self.level = 1
        self.current_hp = 20
        self.max_hp = 20
        self.action = None

    def select_action(self, action):
        if self.state == BattleState.PLAYER_MENU:
            self.action = action
            self.state = BattleState.ACTION_PREVIEW

    def return_to_menu(self):
        self.action = None
        self.state = BattleState.PLAYER_MENU

    @property
    def dialogue_lines(self):
        if self.state == BattleState.PLAYER_MENU:
            return ("* Froggit observa voce.", "* Escolha uma acao.")
        messages = {
            "FIGHT": "O minijogo da arma entrara aqui.",
            "ACT": "A conversa e o input entrarao aqui.",
            "ITEM": "O inventario entrara aqui.",
            "MERCY": "As opcoes de misericordia entrarao aqui.",
        }
        return (f"* {self.action}", messages[self.action], "ESC para voltar ao menu.")
