# Organização atual e limpeza final

> Organização posterior dos materiais: as seis capturas escolhidas para os
> slides ficam em `artifacts/presentation/`. A pedido do autor, capturas restantes,
> relatórios, manifesto e snapshot temporário foram removidos depois desta revisão.
> A conferência de 603 arquivos descrita abaixo registra o estado daquela etapa.

Esta revisão não muda regras, parâmetros de dificuldade, prompts, controles,
sprites ou layout. O objetivo é deixar as responsabilidades fáceis de localizar
e explicar, retirando protótipos sem uso e documentando o código ativo.

## O caminho principal

```text
Main.py                  inicia/encerra Pygame e interpreta argumentos
  game.py                coordena cenas, eventos, áudio e pausa
    battle/controller.py regras e dados de um encontro
    battle/state.py      estados compartilhados pela tela e pelo controlador
    battle/dialogue.py   mensagens do estado atual, sem efeitos sobre a partida
    ui/battle_screen.py  encaminha entrada e apresenta o encontro
```

O ponto de entrada continua `Main.py`, com `run.bat` na raiz. Os outros
iniciadores e ferramentas ficam em `scripts/`; não foi necessário mover de novo
os arquivos que já estavam separados por responsabilidade.

## Onde procurar cada assunto

| Pasta/arquivo | Responsabilidade |
|---|---|
| `models/` | Dados de jogador, inimigos, itens e mochila. |
| `battle/controller.py` | Turnos, dano, uso de poções, equipamento e término da luta. |
| `battle/dialogue.py` | Mensagens de menu, ACT, misericórdia, vitória e derrota. |
| `battle/flavor_text.py` | Reações por inimigo ao golpe e à defesa, estáveis durante a leitura. |
| `battle/act_conversation.py` | Thread e fila que mantêm a janela responsiva. |
| `ai/enemy_chat.py` | Integração com Gemini, histórico e leitura da tag SCORE. |
| `battle/attacks/` | Um arquivo por minijogo de arma, fábrica e resultado. |
| `battle/defense/` | Coração, geometria, sessão e padrões agrupados por inimigo. |
| `ui/` | Componentes, texto, inventário, escala da janela e desenho. |
| `audio/` | Música em streaming e efeitos curtos. |
| `debug/` | Inspeção F3 e seleção manual de ataques para demonstração. |
| `diagnostics.py` | Diagnóstico offline que também pode rodar no EXE. |
| `tests/test_*.py` | Suíte automática sem rede. |
| `tests/check_*.py` | Ferramentas manuais: capturas, comparação visual e ACT real. |

Não confunda um arquivo que não abre sozinho com código sem uso: os módulos
de desenho e de regras são importados. Também não removemos os scripts de
captura só porque eles não participam do loop normal; são ferramentas úteis
para a apresentação.

## Refatorações principais

- `GameApp.process_event()` delega foco da janela, F3, escolha de teste e
  fechamento a métodos com nomes específicos. O caminho de cada evento fica visível.
- `BattleScreen.update()` delega defesa e ataque do jogador. O callback de dano
  virou `_receive_defense_hit()`, com nome e contrato explícitos.
- As mensagens saíram do controlador para `build_dialogue_lines()`. A função só
  lê o estado; a tela ainda usa `controller.dialogue_lines`.
- `BattleState` fica em `battle/state.py`. Imports anteriores pelo controlador
  continuam funcionando porque ele importa a mesma enumeração; não há cópia dos estados.
- Criação de espadas fincadas e de ondas de feixes foi separada de sua atualização.
  A ordem dos sorteios e os valores foram preservados.
- O laço que desenhava um único nome de inimigo virou um desenho direto.
- Os rótulos dos botões F3 agora são associados ao nome do padrão, em vez de
  depender de duas listas paralelas com a mesma ordem.
- Classes e métodos do código ativo receberam docstrings: o que recebem,
  o que devolvem e quais regras controlam. Os contratos das classes-base explicam
  por que `fire()`, `step()` e `draw()` são implementados pelas subclasses.

Docstrings ficam logo dentro de classes e funções. A IDE pode mostrá-las ao
passar o mouse ou abrir ajuda, e `help()` também as consulta. Comentários locais
explicam motivos e contas, como projeção de um ponto sobre um segmento ou o
período de ida e volta do ponteiro. Não adicionamos dependências para documentar.

## Código retirado e dados mantidos

Foram retirados os cinco protótipos de `legacy/`, o método vazio `Enemy.attack()`
e os métodos `print_stats()`/`print_items()` sem chamadas. A interface e o F3 já
apresentam esses dados. O snapshot local guarda o código anterior.

`Player` agora recebe `current_hp` e `max_hp`. Os campos `x`/`y` não tinham uso:
a posição do coração é controlada por `Heart`, que também conhece a arena.
Essa mudança de assinatura foi aplicada na criação do jogador e verificada
pela suíte. Itens continuam usando as classes originais e os mesmos valores.

Preço, raridade e chances originais das armas continuam como dados inspecionáveis.
Eles não foram confundidos com código morto: fazem parte do modelo apresentado
no F3, embora a fórmula atual de dano use precisão em vez de sortear acerto.

## Preservação e validação

Antes de editar, foi gerado um manifesto SHA-256 dos arquivos existentes em
`artifacts/`, `assets/`, `soundtrack/`, `dist/` e do desenho de rascunho na raiz.
São 603 arquivos protegidos, incluindo capturas, músicas, PNGs, EXE e ZIP.
O manifesto fica em `artifacts/history/preserved_files_before_cleanup.json`.
Nenhum deles deve ser apagado, substituído ou reorganizado nesta limpeza.

O snapshot anterior está em `artifacts/history/source_before_cleanup.zip`.
Essa pasta de registros locais é ignorada pelo Git; fontes e guias atuais são
versionados normalmente. Os documentos anteriores continuam disponíveis.

A validação usa os mesmos 125 testes anteriores, o smoke test e a comparação
das 24 telas. A referência visual não foi refeita para acomodar a refatoração:
ela precisa continuar igual. Novos relatórios usam nomes próprios para preservar
os resultados antigos. Não refizemos o build sobre o EXE/ZIP de apresentação;
o script de build continua disponível para gerar uma versão futura.

Resultado final: 125 testes passaram, o smoke test e o diagnóstico offline
passaram, e as 24 telas permaneceram idênticas à referência anterior. O manifesto
confirmou os 603 arquivos protegidos sem alteração. A revisão estática não encontrou
módulos ativos sem referência nem classes/métodos ativos sem docstring (excluindo
os construtores, documentados pelas próprias classes).
