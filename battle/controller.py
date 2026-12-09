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
            "ACT": (
                "Froggit inclina a cabeca e escuta o que voce tem a dizer. "
                "Talvez uma conversa tranquila seja suficiente para encerrar esta luta.\n"
                "Este texto e uma demonstracao local: ainda nao foi enviado pela IA. "
                "A resposta pode ocupar varias paginas, mantendo sempre o mesmo tamanho de fonte.\n"
                "Na proxima etapa, voce podera escrever sua propria mensagem na parte inferior "
                "do painel. Por enquanto, teste a leitura com Enter e volte com Esc ou o botao direito."
            ),
            "ITEM": "O inventario entrara aqui.",
            "MERCY": "As opcoes de misericordia entrarao aqui.",
        }
        return (f"* {self.action}", messages[self.action])
