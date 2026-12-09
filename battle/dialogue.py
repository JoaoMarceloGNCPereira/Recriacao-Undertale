"""Mensagens da batalha. Ler os dados não aplica efeitos nem altera estados."""

from battle.state import BattleState


def build_dialogue_lines(controller):
    """Devolve as mesmas linhas usadas pela caixa de texto para o estado atual."""
    plural = controller.enemy_theme == "knight"
    if controller.state == BattleState.DEFEAT:
        return (
            "* Voce foi derrotado.",
            "Esc ou botao direito: escolher outro inimigo.",
        )
    if controller.state == BattleState.ENEMY_ATTACK:
        return ("* Desvie dos ataques!",)
    if controller.state == BattleState.PLAYER_MENU:
        if controller.mercy_available:
            if controller.surrender_by_strength and not controller.act_convinced:
                return (
                    f"* {controller.enemy_name} {'reconhecem' if plural else 'reconhece'} sua forca.",
                    "* MERCY disponivel: poupar ou continuar lutando.",
                )
            return (
                f"* {controller.enemy_name} {'aceitaram' if plural else 'aceitou'} parar de lutar.",
                "* MERCY esta disponivel para poupar.",
            )
        return (
            f"* {controller.enemy_name} {'observam' if plural else 'observa'} voce.",
            "* Escolha uma acao.",
        )
    if controller.state == BattleState.VICTORY:
        if controller.victory_reason == "defeated":
            return (
                "* Voce venceu!",
                f"{controller.enemy_name} {'foram derrotados' if plural else 'foi derrotado'}.",
                "Vitoria por combate.",
            )
        return (
            "* Voce venceu!",
            f"{controller.enemy_name} {'foram poupados' if plural else 'foi poupado'}.",
            "Vitoria pacifica.",
        )
    if controller.state == BattleState.MERCY_MENU:
        if controller.mercy_available:
            return (
                f"* Poupar {controller.enemy_name}",
                "Enter ou clique no painel para confirmar.",
            )
        return (
            "* Ainda nao e possivel poupar.",
            (
                "Converse no ACT ou reduza a vida do inimigo."
                if controller.surrender_hp_ratio > 0
                else f"Converse com {controller.enemy_name} no ACT primeiro."
            ),
        )
    if controller.state == BattleState.ITEM_MENU:
        return ("* Mochila",)
    if controller.state == BattleState.ACT_INPUT:
        return (
            f"* {controller.enemy_name} {'esperam' if plural else 'espera'} sua mensagem.",
            "Digite na barra abaixo e pressione Enter.",
        )
    if controller.state == BattleState.ACT_WAITING:
        return (
            f"* Aguardando {controller.enemy_name}...",
            "Voce pode voltar ao menu enquanto espera.",
        )
    if controller.state == BattleState.ACT_RESPONSE:
        return (controller.act_text,)
    if controller.state in (BattleState.PLAYER_ATTACK, BattleState.ATTACK_RESULT):
        return (f"* FIGHT: {controller.backpack.attack_type.upper()}",)
    return ("* Escolha uma acao.",)
