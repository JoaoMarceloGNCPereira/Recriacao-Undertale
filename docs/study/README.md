# Estudo completo do AncientTales

Este material explica o código que existe no projeto: papel de cada arquivo,
funcionamento, motivo da divisão e limites. Os exemplos acompanham as chamadas reais.
Não acrescenta regras ao jogo nem substitui os arquivos por outra arquitetura.

O inventário inicial reuniu **126 arquivos**, antes de acrescentar estes capítulos.
Há **81 arquivos Python**: 57 na execução do jogo, dois scripts Python e 22 arquivos
de testes/verificações. Os 57 incluem oito __init__.py. As classes próprias de execução
somam 61, contando enums e dataclasses. Os arquivos de dependências dentro de .venv,
cópias de build/dist e metadados do Git têm seu papel explicado no capítulo 8;
não são milhares de módulos autorais adicionais.

## Ordem de estudo

| Capítulo | Pergunta principal |
|---|---|
| [1. Inicialização e loop](01_startup.md) | Quem abre o programa e o mantém funcionando? |
| [2. Personagens e itens](02_models.md) | Quais objetos existem e como compartilham dados? |
| [3. Regras e IA](03_battle_and_ai.md) | Quem decide estados, turnos e o resultado do ACT? |
| [4. Interface](04_interface.md) | Como texto, botões, painéis e mouse trabalham juntos? |
| [5. Ataques do jogador](05_player_attacks.md) | Como cada arma produz precisão e dano? |
| [6. Defesa e física](06_enemy_defense.md) | Como movem e colidem o coração e os dez padrões? |
| [7. Áudio e inspeção](07_audio_and_debug.md) | Como o som e o F3 funcionam? |
| [8. Execução, entrega e recursos](08_setup_and_delivery.md) | Para que servem BAT, PowerShell, requisitos, Actions e arquivos binários? |
| [9. Testes](09_tests.md) | O que cada arquivo verifica e o que os testes não provam? |
| [10. Conceitos e perguntas](10_concepts_and_questions.md) | Como justificar as escolhas e seguir exemplos completos? |

## O fluxo geral

```mermaid
flowchart TD
    M[Main.py] --> G[GameApp: loop e cenas]
    G --> V[FrontMenuScreen / BattleScreen]
    G --> P[Viewport: escala e mouse]
    V --> C[BattleController: regras]
    C --> D[Player / Enemy / Backpack]
    C --> A[ActConversation: thread e fila]
    A --> E[EnemyChatClient]
    E --> API[Gemini]
    V --> AV[AttackView]
    AV --> AT[PlayerAttack e subclasses]
    AT --> R[AttackResult]
    R --> C
    V --> DV[DefenseView]
    DV --> DR[DefenseRound]
    DR --> H[Heart e padrões]
    DR --> HIT[Callback de contato]
    HIT --> C
```

As setas representam o caminho principal das chamadas/dados, não um diagrama exaustivo
de todos os imports. Há também música, efeitos, mensagens e inspetor.

## Três percursos para dominar

1. **Poção:** índice da UI -> validação no controlador -> consumo na mochila ->
   efeito em Player -> mensagem/flash/som.
2. **FIGHT:** tipo da arma -> sessão -> precisão -> AttackResult -> fórmula de dano ->
   alteração do Enemy -> leitura -> defesa ou encerramento.
3. **ACT:** texto -> controlador -> thread -> cliente Gemini -> fila ->
   controlador no loop principal -> TextBox -> próxima decisão.

As anotações diferenciam dados disponíveis de funcionalidade implementada.
Preço não implica loja; LV não implica progressão; hit_chance não participa do
combate atual; as piadas do esqueleto são avaliadas pelo modelo, não por um detector local.

## Índice de todos os arquivos do inventário

Cada linha aponta para o arquivo e para o capítulo que o explica.
.env é local e ignorado pelo Git; seu conteúdo privado não é reproduzido no estudo.

| Arquivo | Explicação |
|---|---|
| [.env](../../.env) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [.env.example](../../.env.example) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [.gitattributes](../../.gitattributes) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [.github/workflows/delivery.yml](../../.github/workflows/delivery.yml) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [.github/workflows/test.yml](../../.github/workflows/test.yml) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [.gitignore](../../.gitignore) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [ai/__init__.py](../../ai/__init__.py) | [Inicialização e loop](01_startup.md) |
| [ai/enemy_chat.py](../../ai/enemy_chat.py) | [Regras e IA](03_battle_and_ai.md) |
| [app_paths.py](../../app_paths.py) | [Inicialização e loop](01_startup.md) |
| [assets/audio/CREDITS.md](../../assets/audio/CREDITS.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [assets/audio/ui_click.wav](../../assets/audio/ui_click.wav) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [assets/audio/ui_select.wav](../../assets/audio/ui_select.wav) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [assets/Images/img.png](../../assets/Images/img.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [assets/Images/img_1.png](../../assets/Images/img_1.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [assets/Images/img_2.png](../../assets/Images/img_2.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [audio/__init__.py](../../audio/__init__.py) | [Inicialização e loop](01_startup.md) |
| [audio/music.py](../../audio/music.py) | [Áudio e inspeção](07_audio_and_debug.md) |
| [audio/sound_effects.py](../../audio/sound_effects.py) | [Áudio e inspeção](07_audio_and_debug.md) |
| [battle/__init__.py](../../battle/__init__.py) | [Inicialização e loop](01_startup.md) |
| [battle/act_conversation.py](../../battle/act_conversation.py) | [Regras e IA](03_battle_and_ai.md) |
| [battle/attacks/__init__.py](../../battle/attacks/__init__.py) | [Inicialização e loop](01_startup.md) |
| [battle/attacks/axe_attack.py](../../battle/attacks/axe_attack.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/attacks/base.py](../../battle/attacks/base.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/attacks/bow_attack.py](../../battle/attacks/bow_attack.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/attacks/factory.py](../../battle/attacks/factory.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/attacks/result.py](../../battle/attacks/result.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/attacks/staff_attack.py](../../battle/attacks/staff_attack.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/attacks/sword_attack.py](../../battle/attacks/sword_attack.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/controller.py](../../battle/controller.py) | [Regras e IA](03_battle_and_ai.md) |
| [battle/damage.py](../../battle/damage.py) | [Ataques do jogador](05_player_attacks.md) |
| [battle/defense/__init__.py](../../battle/defense/__init__.py) | [Inicialização e loop](01_startup.md) |
| [battle/defense/frog.py](../../battle/defense/frog.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/defense/geometry.py](../../battle/defense/geometry.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/defense/heart.py](../../battle/defense/heart.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/defense/knight.py](../../battle/defense/knight.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/defense/pattern.py](../../battle/defense/pattern.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/defense/round.py](../../battle/defense/round.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/defense/skeleton.py](../../battle/defense/skeleton.py) | [Defesa e física](06_enemy_defense.md) |
| [battle/dialogue.py](../../battle/dialogue.py) | [Regras e IA](03_battle_and_ai.md) |
| [battle/enemies.py](../../battle/enemies.py) | [Personagens e itens](02_models.md) |
| [battle/flavor_text.py](../../battle/flavor_text.py) | [Regras e IA](03_battle_and_ai.md) |
| [battle/setup.py](../../battle/setup.py) | [Personagens e itens](02_models.md) |
| [battle/state.py](../../battle/state.py) | [Regras e IA](03_battle_and_ai.md) |
| [config.py](../../config.py) | [Inicialização e loop](01_startup.md) |
| [debug/__init__.py](../../debug/__init__.py) | [Inicialização e loop](01_startup.md) |
| [debug/attack_launcher.py](../../debug/attack_launcher.py) | [Áudio e inspeção](07_audio_and_debug.md) |
| [debug/inspector.py](../../debug/inspector.py) | [Áudio e inspeção](07_audio_and_debug.md) |
| [determination.ttf](../../determination.ttf) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [diagnostics.py](../../diagnostics.py) | [Inicialização e loop](01_startup.md) |
| [docs/code_map.md](../../docs/code_map.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/completion.md](../../docs/completion.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/current_architecture.md](../../docs/current_architecture.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/download_instructions.txt](../../docs/download_instructions.txt) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/enemy_defense.md](../../docs/enemy_defense.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/enemy_sprites.md](../../docs/enemy_sprites.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/menu_reactions.md](../../docs/menu_reactions.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/player_attacks.md](../../docs/player_attacks.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/presentation_plan.md](../../docs/presentation_plan.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [docs/release_notes.md](../../docs/release_notes.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [game.py](../../game.py) | [Inicialização e loop](01_startup.md) |
| [Main.py](../../Main.py) | [Inicialização e loop](01_startup.md) |
| [models/__init__.py](../../models/__init__.py) | [Inicialização e loop](01_startup.md) |
| [models/entities.py](../../models/entities.py) | [Personagens e itens](02_models.md) |
| [models/items.py](../../models/items.py) | [Personagens e itens](02_models.md) |
| [presentation/AncientTales.pdf](../../presentation/AncientTales.pdf) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/AncientTales.pptx](../../presentation/AncientTales.pptx) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/README.md](../../presentation/README.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/references/attack_sketch.png](../../presentation/references/attack_sketch.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/references/frog_defense_sketch.png](../../presentation/references/frog_defense_sketch.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/references/knight_defense_sketch.png](../../presentation/references/knight_defense_sketch.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/references/skeleton_defense_sketch.png](../../presentation/references/skeleton_defense_sketch.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [presentation/references/undertale_original_reference.png](../../presentation/references/undertale_original_reference.png) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [pyproject.toml](../../pyproject.toml) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [README.md](../../README.md) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [requirements-build.txt](../../requirements-build.txt) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [requirements-dev.txt](../../requirements-dev.txt) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [requirements.txt](../../requirements.txt) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [run.bat](../../run.bat) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [scripts/act_console.py](../../scripts/act_console.py) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [scripts/build.ps1](../../scripts/build.ps1) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [scripts/build.py](../../scripts/build.py) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [scripts/run.ps1](../../scripts/run.ps1) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [soundtrack/toby fox - UNDERTALE Soundtrack - 01 Once Upon a Time.mp3](../../soundtrack/toby%20fox%20-%20UNDERTALE%20Soundtrack%20-%2001%20Once%20Upon%20a%20Time.mp3) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [soundtrack/toby fox - UNDERTALE Soundtrack - 06 Uwa!! So Temperate♫.mp3](../../soundtrack/toby%20fox%20-%20UNDERTALE%20Soundtrack%20-%2006%20Uwa!!%20So%20Temperate%E2%99%AB.mp3) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [soundtrack/toby fox - UNDERTALE Soundtrack - 46 Spear of Justice.mp3](../../soundtrack/toby%20fox%20-%20UNDERTALE%20Soundtrack%20-%2046%20Spear%20of%20Justice.mp3) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [soundtrack/toby fox - UNDERTALE Soundtrack - 59 Spider Dance.mp3](../../soundtrack/toby%20fox%20-%20UNDERTALE%20Soundtrack%20-%2059%20Spider%20Dance.mp3) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [test_act.bat](../../test_act.bat) | [Execução, entrega e recursos](08_setup_and_delivery.md) |
| [tests/check_enemy_defense.py](../../tests/check_enemy_defense.py) | [Testes](09_tests.md) |
| [tests/check_enemy_sprites.py](../../tests/check_enemy_sprites.py) | [Testes](09_tests.md) |
| [tests/check_live_act.py](../../tests/check_live_act.py) | [Testes](09_tests.md) |
| [tests/check_player_attacks.py](../../tests/check_player_attacks.py) | [Testes](09_tests.md) |
| [tests/check_visual_parity.py](../../tests/check_visual_parity.py) | [Testes](09_tests.md) |
| [tests/fixtures/visual_baseline_windows.json](../../tests/fixtures/visual_baseline_windows.json) | [Testes](09_tests.md) |
| [tests/smoke_test.py](../../tests/smoke_test.py) | [Testes](09_tests.md) |
| [tests/test_act_flow.py](../../tests/test_act_flow.py) | [Testes](09_tests.md) |
| [tests/test_ai_chat.py](../../tests/test_ai_chat.py) | [Testes](09_tests.md) |
| [tests/test_app_paths.py](../../tests/test_app_paths.py) | [Testes](09_tests.md) |
| [tests/test_completion.py](../../tests/test_completion.py) | [Testes](09_tests.md) |
| [tests/test_debug_inspector.py](../../tests/test_debug_inspector.py) | [Testes](09_tests.md) |
| [tests/test_defense_adjustments.py](../../tests/test_defense_adjustments.py) | [Testes](09_tests.md) |
| [tests/test_enemy_defense.py](../../tests/test_enemy_defense.py) | [Testes](09_tests.md) |
| [tests/test_enemy_sprites.py](../../tests/test_enemy_sprites.py) | [Testes](09_tests.md) |
| [tests/test_feedback.py](../../tests/test_feedback.py) | [Testes](09_tests.md) |
| [tests/test_flavor_text.py](../../tests/test_flavor_text.py) | [Testes](09_tests.md) |
| [tests/test_front_menu.py](../../tests/test_front_menu.py) | [Testes](09_tests.md) |
| [tests/test_interface.py](../../tests/test_interface.py) | [Testes](09_tests.md) |
| [tests/test_inventory_mercy.py](../../tests/test_inventory_mercy.py) | [Testes](09_tests.md) |
| [tests/test_music.py](../../tests/test_music.py) | [Testes](09_tests.md) |
| [tests/test_player_attacks.py](../../tests/test_player_attacks.py) | [Testes](09_tests.md) |
| [tests/test_text_box.py](../../tests/test_text_box.py) | [Testes](09_tests.md) |
| [ui/__init__.py](../../ui/__init__.py) | [Inicialização e loop](01_startup.md) |
| [ui/attack_view.py](../../ui/attack_view.py) | [Interface](04_interface.md) |
| [ui/battle_screen.py](../../ui/battle_screen.py) | [Interface](04_interface.md) |
| [ui/button.py](../../ui/button.py) | [Interface](04_interface.md) |
| [ui/defense_view.py](../../ui/defense_view.py) | [Interface](04_interface.md) |
| [ui/enemy_sprite.py](../../ui/enemy_sprite.py) | [Interface](04_interface.md) |
| [ui/front_menu_screen.py](../../ui/front_menu_screen.py) | [Interface](04_interface.md) |
| [ui/inventory_view.py](../../ui/inventory_view.py) | [Interface](04_interface.md) |
| [ui/layout.py](../../ui/layout.py) | [Interface](04_interface.md) |
| [ui/menu.py](../../ui/menu.py) | [Interface](04_interface.md) |
| [ui/menu_commands.py](../../ui/menu_commands.py) | [Interface](04_interface.md) |
| [ui/panel.py](../../ui/panel.py) | [Interface](04_interface.md) |
| [ui/text_box.py](../../ui/text_box.py) | [Interface](04_interface.md) |
| [ui/text_input.py](../../ui/text_input.py) | [Interface](04_interface.md) |
| [ui/theme.py](../../ui/theme.py) | [Interface](04_interface.md) |
| [ui/viewport.py](../../ui/viewport.py) | [Interface](04_interface.md) |

## Os próprios arquivos de estudo

docs/study/README.md é este índice. Os capítulos 01 a 10 acima são documentação acrescentada
para explicar o projeto; nenhum é importado pelo aplicativo. O inventário auditado
está relacionado a todos os arquivos existentes antes da criação desse material.
