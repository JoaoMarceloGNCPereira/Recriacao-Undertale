"""Regras da batalha: menu, ACT, itens, dano e condições de vitória."""

from enum import Enum, auto

from battle.act_conversation import ActConversation
from battle.setup import create_starting_backpack
from models.entities import Player
from models.items import Potion, Weapon
from battle.enemies import ENEMIES
from battle.damage import calculate_attack_damage


class BattleState(Enum):
    PLAYER_MENU = auto()
    PLAYER_ATTACK = auto()
    ATTACK_RESULT = auto()
    ENEMY_ATTACK = auto()
    DEFEAT = auto()
    ACT_INPUT = auto()
    ACT_WAITING = auto()
    ACT_RESPONSE = auto()
    ITEM_MENU = auto()
    MERCY_MENU = auto()
    VICTORY = auto()


class BattleController:
    """Regras de um encontro: dados, conversa, mochila, ataques e vitória.

    Não recebe eventos do Pygame nem desenha. A tela chama seus métodos para
    executar uma intenção e depois consulta state e dialogue_lines.
    """

    def __init__(self, act_conversation=None, enemy_key="frog"):
        self.state = BattleState.PLAYER_MENU
        profile = ENEMIES[enemy_key]
        self.enemy = profile["factory"]()
        self.surrender_hp_ratio = profile["surrender_hp_ratio"]
        self.enemy_name = profile["factory"].NAME
        self.enemy_theme = enemy_key
        self.player_name = "PLAYER"
        self.level = 1
        self.player = Player(0, 0, 20, 20)
        self.backpack = create_starting_backpack()
        self.action = None
        self.act_conversation = (
            act_conversation
            if act_conversation is not None
            else ActConversation(enemy_factory=profile["factory"], enemy=self.enemy)
        )
        self.act_text = ""
        self.act_score = 0
        self.act_convinced = False
        self.act_error = False
        self.act_has_response = False
        self.item_action_succeeded = False
        self.attack_weapon = None
        self.attack_result = None
        self.attack_damage = 0
        self.victory_reason = None
        self.previous_pattern = None
        self.item_turn_spent = False
        self.act_turn_spent = False

    def select_action(self, action):
        """Abre uma ação somente a partir do menu principal da batalha."""
        if self.state == BattleState.PLAYER_MENU:
            self.action = action
            if action == "ACT":
                if self.act_conversation.busy:
                    self.state = BattleState.ACT_WAITING
                elif self.act_has_response:
                    self.state = BattleState.ACT_RESPONSE
                else:
                    self.state = BattleState.ACT_INPUT
            elif action == "ITEM":
                self.state = BattleState.ITEM_MENU
            elif action == "MERCY":
                self.state = BattleState.MERCY_MENU
            elif action == "FIGHT":
                weapon = self.backpack.equipped_weapon
                self.attack_weapon = (
                    weapon if weapon and weapon.durability_ratio > 0 else None
                )
                self.attack_result = None
                self.attack_damage = 0
                self.state = BattleState.PLAYER_ATTACK

    def resolve_attack(self, result):
        """Registra dano e desgaste uma vez; o desenho nunca altera HP."""
        if self.state != BattleState.PLAYER_ATTACK:
            return False
        self.attack_result = result
        damage = calculate_attack_damage(
            result.accuracy,
            self.attack_weapon,
            self.player.strength_bonus,
            result.target_bonus,
        )
        self.attack_damage = min(self.enemy.current_hp, damage)
        self.enemy.current_hp = max(0, self.enemy.current_hp - damage)
        if self.attack_weapon is not None:
            weapon = self.attack_weapon
            weapon.durability = max(
                0, round(weapon.durability - weapon.max_durability * 0.05, 6)
            )
            if weapon.durability <= 0:
                self.backpack.equipped_weapon = None
        self.state = BattleState.ATTACK_RESULT
        return True

    def finish_attack_result(self):
        """Depois da leitura, vence, oferece misericórdia ou inicia a defesa."""
        if self.state != BattleState.ATTACK_RESULT:
            return
        if self.enemy.current_hp <= 0:
            self.victory_reason = "defeated"
            self.state = BattleState.VICTORY
            self.action = None
        elif self.mercy_available:
            self.action = None
            self.state = BattleState.PLAYER_MENU
        else:
            self.start_defense()

    def start_defense(self):
        if self.state in (BattleState.VICTORY, BattleState.DEFEAT):
            return
        self.action = None
        self.item_turn_spent = False
        self.act_turn_spent = False
        self.state = BattleState.ENEMY_ATTACK

    def receive_enemy_hit(self, damage):
        """Defesa das poções reduz dano, mas um contato sempre tira pelo menos 1 HP."""
        if self.state != BattleState.ENEMY_ATTACK:
            return False
        self.player.current_hp = max(
            0, self.player.current_hp - max(1, damage - self.player.defense_bonus)
        )
        if self.player.current_hp == 0:
            self.state = BattleState.DEFEAT
        return self.player.current_hp > 0

    def finish_defense(self):
        if self.state == BattleState.ENEMY_ATTACK:
            self.state = BattleState.PLAYER_MENU
            self.action = None

    def send_act(self, message):
        """Inicia uma única requisição, se a barra de conversa estiver ativa."""
        if (
            self.state != BattleState.ACT_INPUT
            or not self.act_conversation.send_message(
                message, self.enemy.current_hp, self.enemy.max_hp
            )
        ):
            return False
        self.act_has_response = False
        self.state = BattleState.ACT_WAITING
        return True

    def update(self):
        """Recolhe uma resposta pronta. True pede à tela que atualize o diálogo."""
        result = self.act_conversation.get_completed_response()
        if (
            result is None
            or self.state in (BattleState.VICTORY, BattleState.DEFEAT)
            or self.enemy.current_hp <= 0
        ):
            return False
        was_mercy_available = self.mercy_available
        self.act_text = result["dialogue"]
        if result["score"] is not None:
            self.act_score = result["score"]
        if not result["error"]:
            self.act_convinced = self.act_convinced or result["convinced"]
        self.act_error = result["error"]
        self.act_turn_spent = not self.act_error and not self.act_convinced
        self.act_has_response = True
        # Sair do ACT não cancela a rede; guarda a resposta sem tirar o jogador do menu.
        if self.state == BattleState.ACT_WAITING:
            self.state = BattleState.ACT_RESPONSE
            return True
        if self.state == BattleState.MERCY_MENU:
            return True
        if (
            self.state == BattleState.PLAYER_MENU
            and self.mercy_available != was_mercy_available
        ):
            return True
        return False

    def finish_act_reading(self):
        self.act_has_response = False
        if self.act_error or self.mercy_available or not self.act_turn_spent:
            self.state = BattleState.ACT_INPUT
        else:
            self.start_defense()

    def return_to_menu(self):
        if self.state in (
            BattleState.VICTORY,
            BattleState.ATTACK_RESULT,
            BattleState.ENEMY_ATTACK,
            BattleState.DEFEAT,
        ):
            return
        if self.item_turn_spent or self.act_turn_spent:
            self.start_defense()
            return
        self.action = None
        self.state = BattleState.PLAYER_MENU

    @property
    def surrender_by_strength(self):
        """O arquimago não implora: apenas os perfis com limite positivo se rendem."""
        return 0 < self.enemy.current_hp <= self.enemy.max_hp * self.surrender_hp_ratio

    @property
    def mercy_available(self):
        return (
            (self.act_convinced or self.surrender_by_strength)
            and self.enemy.current_hp > 0
            and self.state not in (BattleState.VICTORY, BattleState.DEFEAT)
        )

    def spare_enemy(self):
        """A aceitação da IA libera a opção, mas só esta confirmação vence a luta."""
        if self.state != BattleState.MERCY_MENU or not self.mercy_available:
            return False
        self.state = BattleState.VICTORY
        self.victory_reason = "spared"
        self.action = None
        return True

    def use_inventory_item(self, index):
        """Aplica a ação e devolve sua mensagem; o resultado também orienta som/flash."""
        self.item_action_succeeded = False
        if self.state != BattleState.ITEM_MENU or not 0 <= index < len(
            self.backpack.items
        ):
            return "Nenhum item selecionado."
        item = self.backpack.items[index]
        if isinstance(item, Weapon):
            return self._toggle_equipped_weapon(item)
        if not isinstance(item, Potion):
            return "Este item nao tem uso em batalha."
        return self._use_potion(item)

    def _toggle_equipped_weapon(self, weapon):
        if not self.backpack.equip_weapon(weapon):
            return "Nao e possivel equipar uma arma quebrada."
        self.item_action_succeeded = True
        if self.backpack.equipped_weapon:
            return "Arma equipada."
        return "Sem arma: ataque padrao de espada."

    def _use_potion(self, item):
        """Não consome cura sem efeito; limita HP e soma os bônus da poção."""
        if item.durability_ratio <= 0 or item.quantity <= 0:
            return "Esta pocao nao pode ser usada."
        player = self.player
        healing = min(
            max(0, player.max_hp - player.current_hp), max(0, item.healing_points)
        )
        strength = max(0, item.strength_points)
        defense = max(0, item.defense_points)
        if healing == 0 and strength == 0 and defense == 0:
            return "Sem efeito agora; a pocao foi guardada."
        if not self.backpack.consume_item(item):
            return "Esta pocao acabou."
        player.current_hp += healing
        player.strength_bonus += strength
        player.defense_bonus += defense
        self.item_action_succeeded = True
        self.item_turn_spent = True
        return f"Usou pocao: HP +{healing} | FOR +{strength} | DEF +{defense}"

    @property
    def dialogue_lines(self):
        plural = self.enemy_theme == "knight"
        if self.state == BattleState.DEFEAT:
            return (
                "* Voce foi derrotado.",
                "Esc ou botao direito: escolher outro inimigo.",
            )
        if self.state == BattleState.ENEMY_ATTACK:
            return ("* Desvie dos ataques!",)
        if self.state == BattleState.PLAYER_MENU:
            if self.mercy_available:
                if self.surrender_by_strength and not self.act_convinced:
                    return (
                        f"* {self.enemy_name} {'reconhecem' if plural else 'reconhece'} sua forca.",
                        "* MERCY disponivel: poupar ou continuar lutando.",
                    )
                return (
                    f"* {self.enemy_name} {'aceitaram' if plural else 'aceitou'} parar de lutar.",
                    "* MERCY esta disponivel para poupar.",
                )
            return (
                f"* {self.enemy_name} {'observam' if plural else 'observa'} voce.",
                "* Escolha uma acao.",
            )
        if self.state == BattleState.VICTORY:
            if self.victory_reason == "defeated":
                return (
                    "* Voce venceu!",
                    f"{self.enemy_name} {'foram derrotados' if plural else 'foi derrotado'}.",
                    "Vitoria por combate.",
                )
            return (
                "* Voce venceu!",
                f"{self.enemy_name} {'foram poupados' if plural else 'foi poupado'}.",
                "Vitoria pacifica.",
            )
        if self.state == BattleState.MERCY_MENU:
            if self.mercy_available:
                return (
                    f"* Poupar {self.enemy_name}",
                    "Enter ou clique no painel para confirmar.",
                )
            return (
                "* Ainda nao e possivel poupar.",
                (
                    "Converse no ACT ou reduza a vida do inimigo."
                    if self.surrender_hp_ratio > 0
                    else f"Converse com {self.enemy_name} no ACT primeiro."
                ),
            )
        if self.state == BattleState.ITEM_MENU:
            return ("* Mochila",)
        if self.state == BattleState.ACT_INPUT:
            return (
                f"* {self.enemy_name} {'esperam' if plural else 'espera'} sua mensagem.",
                "Digite na barra abaixo e pressione Enter.",
            )
        if self.state == BattleState.ACT_WAITING:
            return (
                f"* Aguardando {self.enemy_name}...",
                "Voce pode voltar ao menu enquanto espera.",
            )
        if self.state == BattleState.ACT_RESPONSE:
            return (self.act_text,)
        if self.state in (BattleState.PLAYER_ATTACK, BattleState.ATTACK_RESULT):
            return (f"* FIGHT: {self.backpack.attack_type.upper()}",)
        return ("* Escolha uma acao.",)
