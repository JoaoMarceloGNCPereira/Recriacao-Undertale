# Mapa do código e guia da limpeza

> Para a limpeza final após concluir o jogo, consulte
> [Organização atual](current_architecture.md). Este documento registra a etapa anterior.

Este documento registra a refatoração anterior aos ataques. A etapa seguinte,
já implementada, está em [Ataques do jogador](player_attacks.md): inclui dano,
quatro armas e a vida do inimigo compartilhada com o ACT.

Esta etapa preserva a jogabilidade e reorganiza os nomes, arquivos e funções.
Não altera layout, controles, áudio, personalidade dos inimigos nem valores de itens.
As capturas de desenvolvimento ficam em `artifacts/previews/`.

## 1. Onde começar a leitura

1. `Main.py`: argumentos, inicialização e encerramento do Pygame.
2. `game.py`: loop, cenas e execução dos comandos do usuário.
3. `ui/front_menu_screen.py`: início, configurações e seleção de inimigo.
4. `ui/menu_commands.py`: descrição das ações escolhidas nesses menus.
5. `battle/controller.py`: estados e regras de um encontro.
6. `ui/battle_screen.py`: apresentação do encontro e encaminhamento da entrada.
7. `models/`: jogador, inimigos, itens e mochila usados nessas regras.

O ciclo permanece: eventos → atualização com dt → desenho. Cada função deve
explicar sua intenção pelo nome; comentários descrevem motivos e limites.

## 2. Responsabilidades

Cada `__init__.py` identifica um pacote Python. Ele pode conter apenas uma
docstring descrevendo a pasta: não precisa executar regras. Essa descrição é
visível pela IDE e por `help()`. Os módulos funcionais continuam separados.
Python moderno também permite pacotes de namespace sem esse arquivo, mas aqui
o mantemos para tornar explícito quais pastas formam pacotes da aplicação.

| Local | Responsabilidade |
|---|---|
| `models/` | Dados dos objetos e operações de mochila, sem desenho. |
| `battle/` | Estados, conversa pendente, uso de itens e misericórdia. |
| `ui/` | Geometria, apresentação e interpretação da entrada local. |
| `ai/` | Cliente Gemini, prompt e interpretação de SCORE. |
| `audio/` | Música e efeitos com volumes independentes. |
| `debug/` | Inspeção visual sem edição dos dados. |
| `scripts/` | Preparação do ambiente e conversa de terminal. |
| `tests/` | Fluxos automáticos sem rede e verificações manuais separadas. |
| `legacy/` | Referências históricas fora da execução atual. |
| `artifacts/previews/` | Prints e resultados locais, ignorados pelo Git. |

`config.py` reúne cenas e constantes de execução. Medidas da batalha ficam em
`ui/layout.py`; cores e cache de fontes, em `ui/theme.py`. `app_paths.py` localiza
os recursos mesmo quando o programa é iniciado de outra pasta.

## 3. O trecho da print: números viraram intenções

Antes, o menu devolvia `(0, -1)` e o jogo precisava lembrar que o índice 0
significava música apenas na página de configurações. Agora ele devolve:

```python
MenuCommand(
    action=MenuAction.ADJUST_MUSIC_VOLUME,
    adjustment=-1,
)
```

O código que recebe a opção fica explícito:

```python
if command.action == MenuAction.ADJUST_MUSIC_VOLUME:
    self._change_music_volume(command.adjustment)
```

O significado acompanha a opção, não sua posição. O índice continua existindo
para navegar pela lista visual, mas não decide qual regra será executada.
`_change_window_size()` cuida somente da janela. `VOLUME_STEP` nomeia o passo de
5%, e `Scene` nomeia as telas gerais.

`MenuAction` é uma enumeração: uma lista de nomes válidos. `MenuCommand` é uma
dataclass de três campos: ação, ajuste e chave do inimigo. O Python escreve seu
construtor. Ela não possui callbacks ou regras escondidas.

## 4. Funções com uma tarefa por vez

`BattleScreen.handle_event()` encaminha a entrada para `_handle_act_input()`,
`_handle_inventory_input()`, `_handle_mercy_input()`, `_handle_action_menu_input()`
ou `_handle_reading_input()`. A função principal deixa de misturar todos os detalhes.

As regras continuam em `BattleController`: `use_inventory_item()` distingue o
tipo e delega para `_use_potion()` ou `_toggle_equipped_weapon()`. `InventoryView`
separa o desenho das linhas, da mensagem e da navegação. Ela não consome objetos.

Os comentários explicam decisões como guardar a referência de um item antes de
consumir a última unidade, preservar a música entre ações e isolar filas de IA
entre encontros. Funções simples não precisam de comentários repetindo seu nome.

## 5. Correspondência de caminhos e nomes

| Antes | Agora |
|---|---|
| `Items.py` | `models/items.py` |
| `Entities.py` | `models/entities.py` |
| `AI_Chat.py` | `ai/enemy_chat.py` |
| `AppPaths.py` | `app_paths.py` |
| `music_player.py`, `sound_effects.py` | `audio/music.py`, `audio/sound_effects.py` |
| `debug_inspector.py` | `debug/inspector.py` |
| `StartScreen` | `FrontMenuScreen`, em `ui/front_menu_screen.py` |
| `ActChat` | `ActConversation`, em `battle/act_conversation.py` |
| `EnemyAIChat` | `EnemyChatClient` |
| `ItemsCreator` | `ItemFactory` |
| `FontBook.get()` | `FontCache.get_font()` |
| `GameApp.screen` | `GameApp.battle_screen` |
| `listItems` | `items` |
| `currentHp`, `maxHp` | `current_hp`, `max_hp` |
| `currentDurability`, `totalDurability` | `durability`, `max_durability` |
| `pointsCure`, `pointsStrength`, `pointsDefense` | `healing_points`, `strength_points`, `defense_points` |
| `damageMax`, `damageMin`, `damageMultiplier` | `max_damage`, `min_damage`, `damage_multiplier` |
| `chanceHit`, `chanceCritical` | `hit_chance`, `critical_chance` |
| `createPotion()`, `createSword()`, `createBow()` | `create_potion()`, `create_sword()`, `create_bow()` |
| `addItem()`, `removeItem()` | `add_item()`, `remove_item()` |
| `ai_chat`, `act_chat` | `chat_client`, `act_conversation` |
| `ActChat.send()`, `poll()` | `ActConversation.send_message()`, `get_completed_response()` |
| `TextBox.advance()` | `advance_or_complete_page()` |
| `clamp_selection()` | `keep_selection_in_bounds()` |

As classes `Item`, `Potion`, `Weapon`, `Backpack`, `Player`, `Enemy`, `Frog`,
`Knight` e `Skeleton` foram reaproveitadas. Valores de atributos e presets não
foram rebalanceados. Chamadas internas e testes foram atualizados; código externo
copiado de versões antigas precisa adotar os novos nomes. Não há duas APIs de aliases.

O F3 mostra os nomes novos porque lê os objetos reais. Isso é esperado; os dados
e a jogabilidade permanecem os mesmos. `Main.py` conserva o nome conhecido como
ponto de entrada, enquanto os outros arquivos ativos seguem snake_case.

## 6. Legado, atalhos e prints

Os protótipos de botão, renderer, batalha, ataque e calculadora estão em `legacy/`.
Seu conteúdo foi preservado para referência e não participa dos imports, testes
ou formatação da aplicação. Alguns imports desses exemplos pertencem à versão antiga.

`run.bat` e `test_act.bat` continuam acessíveis na raiz. O script PowerShell foi
para `scripts/run.ps1` e calcula a raiz a partir da própria localização. A conversa
de terminal foi para `scripts/act_console.py`, que também resolve seus imports.

As prints existentes foram movidas para `artifacts/previews/`, sem exclusão.
Novas capturas devem usar essa pasta. O teste de conversa cria a pasta de saída
quando necessário. PNGs gerados e caches `.pyc` não devem ser versionados.

## 7. Verificação e formatação

A suíte anterior passou antes da mudança. Os testes foram atualizados para os
imports e nomes novos, preservando as verificações. Dois testes adicionais
verificam comandos explícitos e opções reordenadas: eram 79 testes nesta etapa;
com os ataques, a suíte passou a 101.

`tests/check_visual_parity.py` compara pixels de 24 telas locais sem chamar IA.
A referência em `tests/fixtures/visual_baseline_windows.json` foi gerada da versão
anterior à refatoração e depois atualizada para a mudança intencional do FIGHT,
em Windows com pygame-ce 2.5.8. Outra versão de SDL/fontes
pode produzir pixels diferentes; por isso esse teste visual não bloqueia o CI Linux.

Os prompts e as regras da IA foram preservados, e a rede não é necessária para
verificar organização. `tests/check_live_act.py` continua separado e usa a API real.

Black padroniza indentação e quebras de linha com configuração em `pyproject.toml`.
É uma ferramenta opcional de desenvolvimento, listada em `requirements-dev.txt`,
sem mudar as bibliotecas exigidas para jogar.

Após esta limpeza, foram implementados os quatro ataques e o dano. A próxima
etapa é defesa, turnos e derrota, descrita em `player_attacks.md`.
