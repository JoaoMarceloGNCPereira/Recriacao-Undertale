# Histórico da organização do código

Comecei com classes e testes concentrados na raiz. Conforme a interface e a
batalha cresceram, separei os arquivos para distinguir dados, regras, desenho,
áudio e integração com a IA.

## Mudança dos arquivos

| Caminho anterior | Caminho atual |
|---|---|
| `Items.py` | `models/items.py` |
| `Entities.py` | `models/entities.py` |
| `AI_Chat.py` | `ai/enemy_chat.py` |
| `AppPaths.py` | `app_paths.py` |
| `music_player.py` | `audio/music.py` |
| `sound_effects.py` | `audio/sound_effects.py` |
| `debug_inspector.py` | `debug/inspector.py` |
| `ui/start_screen.py` | `ui/front_menu_screen.py` |
| `battle/act_chat.py` | `battle/act_conversation.py` |
| `test_act.py` | `scripts/act_console.py` |
| `run.ps1` | `scripts/run.ps1` |

`run.bat` e `test_act.bat` ficaram na raiz como atalhos. `Main.py` continua
sendo o ponto de entrada conhecido do programa.

## Padronização dos nomes

Usei `PascalCase` nas classes e `snake_case` em funções, variáveis e arquivos.
Alguns nomes anteriores tinham a ordem das palavras pouco clara ou misturavam
convenções.

| Nome anterior | Nome atual |
|---|---|
| `ItemsCreator` | `ItemFactory` |
| `EnemyAIChat` | `EnemyChatClient` |
| `ActChat` | `ActConversation` |
| `StartScreen` | `FrontMenuScreen` |
| `FontBook.get()` | `FontCache.get_font()` |
| `listItems` | `items` |
| `currentHp` / `maxHp` | `current_hp` / `max_hp` |
| `currentDurability` / `totalDurability` | `durability` / `max_durability` |
| `pointsCure` / `pointsStrength` / `pointsDefense` | `healing_points` / `strength_points` / `defense_points` |
| `damageMax` / `damageMin` | `max_damage` / `min_damage` |
| `chanceHit` / `chanceCritical` | `hit_chance` / `critical_chance` |
| `createPotion()` / `createSword()` | `create_potion()` / `create_sword()` |
| `addItem()` / `removeItem()` | `add_item()` / `remove_item()` |

## Comandos dos menus

O menu inicial devolvia pares como `(0, -1)`. O controlador precisava interpretar
o índice conforme a tela. Troquei esse retorno por `MenuCommand`:

```python
MenuCommand(action=MenuAction.ADJUST_MUSIC_VOLUME, adjustment=-1)
```

O índice continua servindo para selecionar o botão visual. O significado da
ação acompanha o comando, mesmo quando a ordem dos botões muda.
`MenuAction` reúne as ações válidas; `MenuCommand` agrupa ação, ajuste e
identificador do inimigo.

## Pacotes Python

Os arquivos `__init__.py` identificam explicitamente os pacotes do projeto.
Alguns contêm apenas uma docstring com a responsabilidade da pasta. As classes
e funções funcionais ficam nos outros módulos do pacote.

## Etapas da separação

Primeiro separei modelos, áudio e interface. Depois acrescentei os minijogos,
os padrões de defesa e o inspetor. Na limpeza final, extraí `BattleState` para
`battle/state.py` e a montagem das mensagens para `battle/dialogue.py`.

As classes de item e de inimigo foram reaproveitadas. Os presets de dano e os
prompts não foram modificados apenas por causa da reorganização. Alterações
posteriores de dificuldade e personalidade pertencem às respectivas funcionalidades.

## Protótipos e registros

Os cinco protótipos antigos foram retirados da árvore ativa quando confirmei
que não havia imports ou chamadas. As versões anteriores continuam no histórico
Git, inclusive até o commit `b5e8c73`.

As imagens de progresso estão incorporadas à apresentação final, em
`presentation/AncientTales.pptx`. Os rascunhos originais ficam em
`presentation/references/`. Retirei os scripts usados só para montar os slides,
as cópias intermediárias, os relatórios e as capturas duplicadas.

`artifacts/previews/` é criado sob demanda pelos scripts de verificação visual.
Essa pasta é uma saída de teste e não faz parte da entrega.
