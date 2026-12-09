# Planejamento da apresentação

Vou apresentar no meu computador. Tenho dois minutos, com os últimos trinta
segundos reservados para o jogo. O foco é explicar a proposta, mostrar a
organização por objetos e demonstrar o diferencial do ACT.

## Ordem e tempo

| Tempo | Tela | Assunto |
|---|---|---|
| 0:00–0:20 | Título e referência visual | Tema, inspiração e motivação. |
| 0:20–0:45 | Diagrama de classes | Entidades e herança. |
| 0:45–1:05 | Blocos da arquitetura | Ferramentas e responsabilidades. |
| 1:05–1:30 | Fluxo da batalha | Funcionamento e principal desafio. |
| 1:30–2:00 | Jogo aberto | Conversa no ACT e um padrão de defesa. |

## Abertura — 20 segundos

Meu projeto é um jogo de batalhas inspirado em Undertale, que permite lutar
ou resolver encontros pacificamente. Escolhi esse formato para explorar
orientação a objetos e interação com inteligência artificial. O diferencial
é substituir as respostas prontas por uma conversa livre com os inimigos.

## Entidades — 25 segundos

Modelei jogador, inimigos, itens e mochila como objetos. Sapo, cavaleiros e
esqueleto herdam características de Enemy, mas têm personalidades e ataques
próprios. Poções e armas herdam de Item. Isso permite reaproveitar a estrutura
comum e manter as diferenças organizadas.

```mermaid
classDiagram
    Enemy <|-- Frog
    Enemy <|-- Knight
    Enemy <|-- Skeleton
    Item <|-- Potion
    Item <|-- Weapon
    Backpack o-- Item : guarda
    BattleController --> Player
    BattleController --> Enemy
    BattleController --> Backpack
```

Knight representa a dupla como um único encontro. Player guarda vida e bônus;
a mochila pertence ao controlador. A posição na defesa fica em Heart.

## Ferramentas e arquivos — 20 segundos

Usei Python com pygame-ce para gráficos, eventos e áudio, e a API Gemini para os
diálogos. Separei os modelos em models, as regras em battle e a interface em ui.
O controlador decide o que acontece; a interface apresenta o resultado.

No slide, vou mostrar só esses três blocos e os nomes das ferramentas.
A árvore completa de arquivos fica fora da fala principal.

## Fluxo e desafio — 25 segundos

A batalha alterna entre escolha da ação, resolução e defesa. Cada arma tem um
minijogo, e os inimigos têm dez padrões de ataque no total. O principal desafio
foi esperar a IA sem congelar o jogo. Separei a requisição em uma thread e recebo
o resultado por uma fila.

```mermaid
flowchart LR
    A[Escolha da ação] --> B[Resolução]
    B --> C[Defesa]
    C --> A
    B --> D[Vitória ou misericórdia]
    C --> E[Derrota]
```

A fala descreve o ciclo geral. Na implementação, erros de rede, rendição e ações
de equipamento têm regras próprias e não provocam uma defesa obrigatória.

## Demonstração — 30 segundos

- 0–12 s: deixar aberta uma resposta real já recebida no ACT e mostrar a personalidade.
- 12–27 s: abrir F3 e selecionar CHUVA para demonstrar o coração desviando.
- 27–30 s: concluir com a integração entre diálogo e batalha.

Fala durante a execução:

> Aqui a IA responde interpretando o personagem. Para mostrar a defesa sem
> depender do sorteio, escolho este padrão pelo modo de teste. O coração desvia,
> recebe dano por colisão e volta ao menu ao sobreviver.

Não vou depender de uma nova resposta da API durante a demonstração.
A conversa estará pronta antes de começar. O botão de teste é uma ferramenta
do próprio projeto, não uma simulação de resposta da IA.

## Preparação

- Ensaiar mirando 1min50s, deixando margem para as trocas de tela.
- Deixar slides e jogo abertos, sem instalar dependências durante a apresentação.
- Usar o código atual por run.bat; o EXE preservado é de uma versão anterior.
- Conferir som e conexão antes de preparar a conversa do ACT.
- Usar as imagens de artifacts/presentation para comparar o início e o resultado.
- Enviar o link do GitHub pelo Classroom e conferir o acesso.
- Lembrar que o professor usa Mac: meu EXE Windows não executa diretamente lá.

## Notas para as perguntas

| Assunto | Resposta que preciso dominar |
|---|---|
| Herança | Enemy fornece a estrutura comum dos inimigos; Item, a dos itens. |
| Polimorfismo | Cada minijogo implementa o mesmo conjunto de operações de forma diferente. |
| Composição | O controlador reúne jogador, inimigo e mochila; a mochila guarda itens. |
| Thread e fila | A thread espera a API; a fila entrega os dados ao loop principal. |
| IA | A API interpreta o personagem e devolve SCORE; o controlador decide a vitória. |
| Dano | A precisão do minijogo define o dano dentro dos limites da arma. |
| Verificação | 128 testes offline, comparação visual e chamadas reais ao ACT. |
| Escopo | Batalhas e menus; sem mundo explorável ou progresso persistente. |
| Desenvolvimento | Usei assistência de IA na implementação e revisão; preciso explicar as decisões e o código que entrego. |

O nome definitivo ainda está em aberto. A descrição de trabalho é
“Batalhas inspiradas em Undertale com IA”.
