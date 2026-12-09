"""Estado do menu e da conversa ACT, separado do desenho."""
from enum import Enum, auto

from battle.act_chat import ActChat


class BattleState(Enum):
    PLAYER_MENU = auto()
    ACTION_PREVIEW = auto()
    ACT_INPUT = auto()
    ACT_WAITING = auto()
    ACT_RESPONSE = auto()


class BattleController:
    # Dados de demonstração até a integração das entidades nas próximas etapas.
    def __init__(self, act_chat=None):
        self.state = BattleState.PLAYER_MENU
        self.enemy_name = "FROGGIT"
        self.player_name = "PLAYER"
        self.level = 1
        self.current_hp = 20
        self.max_hp = 20
        self.action = None
        self.act_chat = act_chat if act_chat is not None else ActChat()
        self.act_text = ""
        self.act_score = 0
        self.act_convinced = False
        self.act_error = False
        self.act_has_response = False

    def select_action(self, action):
        if self.state == BattleState.PLAYER_MENU:
            self.action = action
            if action == "ACT":
                if self.act_chat.busy:
                    self.state = BattleState.ACT_WAITING
                elif self.act_has_response:
                    self.state = BattleState.ACT_RESPONSE
                else:
                    self.state = BattleState.ACT_INPUT
            else:
                self.state = BattleState.ACTION_PREVIEW

    def send_act(self, message):
        if self.state != BattleState.ACT_INPUT or not self.act_chat.send(message):
            return False
        self.act_has_response = False
        self.state = BattleState.ACT_WAITING
        return True

    def update(self):
        result = self.act_chat.poll()
        if result is None:
            return False
        self.act_text = result["dialogue"]
        if result["score"] is not None:
            self.act_score = result["score"]
        self.act_convinced = result["convinced"]
        self.act_error = result["error"]
        self.act_has_response = True
        # Sair do ACT não cancela a rede; guarda a resposta sem tirar o jogador do menu.
        if self.state == BattleState.ACT_WAITING:
            self.state = BattleState.ACT_RESPONSE
            return True
        return False

    def finish_act_reading(self):
        self.act_has_response = False
        self.state = BattleState.ACT_INPUT

    def return_to_menu(self):
        self.action = None
        self.state = BattleState.PLAYER_MENU

    @property
    def dialogue_lines(self):
        if self.state == BattleState.PLAYER_MENU:
            return ("* Froggit observa voce.", "* Escolha uma acao.")
        if self.state == BattleState.ACT_INPUT:
            return ("* Froggit espera sua mensagem.", "Digite na barra abaixo e pressione Enter.")
        if self.state == BattleState.ACT_WAITING:
            return ("* Aguardando Froggit...", "Voce pode voltar ao menu enquanto espera.")
        if self.state == BattleState.ACT_RESPONSE:
            return (self.act_text,)
        messages = {
            "FIGHT": "O minijogo da arma entrara aqui.",
            "ITEM": "O inventario entrara aqui.",
            "MERCY": "As opcoes de misericordia entrarao aqui.",
        }
        return (f"* {self.action}", messages[self.action])
