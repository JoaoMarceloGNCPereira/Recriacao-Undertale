# Arquitetura do projeto

Organizei o jogo por responsabilidade. Os modelos guardam dados, o controlador
aplica as regras e a interface desenha o estado atual. Mantive nomes de arquivos,
classes e funções em inglês e usei docstrings em português para registrar as
decisões e os contratos dos métodos.

## Inicialização e ciclo principal

```text
Main.py → GameApp → eventos → atualização com dt → desenho
```

`Main.py` interpreta os argumentos, inicia o Pygame e garante seu encerramento.
`GameApp` coordena as cenas de início, configurações, seleção de inimigo e batalha.
Dentro da batalha, `BattleState` identifica qual ação recebe entrada.

Separei as mensagens em `battle/dialogue.py`. A função `build_dialogue_lines()`
lê os dados do controlador sem mudar vida, inventário ou estado. As reações aos
golpes e às esquivas ficam em `battle/flavor_text.py`.

## Divisão dos arquivos

| Local | Responsabilidade |
|---|---|
| `models/entities.py` | Jogador, inimigos, vida, bônus e personalidade. |
| `models/items.py` | Itens, poções, armas, mochila e fábrica de itens. |
| `battle/controller.py` | Ações, turnos, dano, desgaste, misericórdia e término. |
| `battle/state.py` | Enumeração dos estados do encontro. |
| `battle/dialogue.py` | Mensagens correspondentes ao estado atual. |
| `battle/flavor_text.py` | Reações locais, sem modificar a dificuldade ou a IA. |
| `battle/act_conversation.py` | Thread da requisição e fila de respostas. |
| `battle/attacks/` | Quatro minijogos de arma e resultado de precisão. |
| `battle/defense/` | Coração, geometria, sessão de defesa e dez padrões inimigos. |
| `ui/` | Painéis, botões, texto, inventário, sprites e escala da janela. |
| `ai/enemy_chat.py` | Integração com Gemini, histórico e interpretação de SCORE. |
| `audio/` | Música e efeitos com volumes independentes. |
| `debug/` | Inspetor F3 e seleção manual dos padrões. |
| `scripts/` | Preparação do ambiente, build e conversa de terminal. |
| `diagnostics.py` | Diagnóstico offline do código e do executável. |
| `tests/` | Testes automáticos, capturas e verificações com a API real. |
| `presentation/` | PowerPoint final, PDF e referências visuais originais. |

## Objetos e responsabilidades

`Player` guarda HP e bônus do encontro. A posição na arena pertence a `Heart`,
que controla movimento, gravidade, limites e invulnerabilidade.

`Enemy` guarda HP e os dados de personalidade. `Frog`, `Knight` e `Skeleton`
herdam essa estrutura. `Knight` representa os dois cavaleiros juntos, com uma
vida e um score compartilhados. O cliente de IA só é criado quando necessário.

`Backpack` guarda objetos `Item` e uma referência à arma equipada.
`Potion` e `Weapon` especializam os dados do item. `ItemFactory` monta os
presets usados na mochila inicial.

## Organização das funções

Dividi o tratamento de eventos de `GameApp` em operações de foco, inspeção,
navegação e fechamento. Na tela da batalha, atualização de defesa e atualização
do ataque do jogador têm métodos separados.

Os minijogos implementam `fire()`, `update_motion()` e `draw()`. Os padrões
inimigos implementam `step()` e `draw()`. As classes-base reúnem a parte comum
de temporização e entrada; o controlador continua sendo responsável pelo HP.

Mantive valores e ordem dos sorteios ao separar a criação das espadas fincadas
e das ondas de feixes. Os rótulos do F3 estão associados ao nome de cada padrão,
sem depender de listas paralelas.

## Código anterior e documentação

Retirei cinco protótipos sem imports, o método vazio `Enemy.attack()` e os
métodos `print_stats()` e `print_items()` sem chamadas. O histórico Git
preserva as versões anteriores. A posição antiga `Player.x/y` também saiu:
ela já era controlada pelo coração.

Preço, raridade e chances originais continuam como dados inspecionáveis.
O dano atual usa precisão do minijogo, sem sortear as chances de acerto e crítico.

As docstrings registram a finalidade, os retornos e os limites dos métodos.
Comentários locais explicam contas e decisões, como a projeção usada na colisão
de segmentos e o movimento de ida e volta do ponteiro.

## Verificação e materiais

A limpeza passou nos 125 testes existentes e manteve as 24 telas da referência
visual. Com as reações de menu, a suíte passou a 128 testes. O diagnóstico offline
também carrega os três sprites, as quatro armas e os dez padrões.

Os recursos usados pelo jogo permanecem em `assets/`, `soundtrack/` e no arquivo
`determination.ttf`. A apresentação final fica em `presentation/`, com os
rascunhos e a referência de Undertale em `presentation/references/`.

As capturas de progresso estão incorporadas aos slides. Retirei versões antigas
da apresentação, arquivos de montagem, relatórios, backups, caches, configuração
da IDE e a distribuição Windows antiga. O código de build continua em `scripts/`.
O histórico Git preserva o código das etapas anteriores.

O ambiente `.venv` e a configuração `.env` continuam disponíveis localmente para
executar o projeto. Ambos são ignorados pelo Git e não integram a entrega do código.
