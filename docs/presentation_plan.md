# Planejamento da apresentação

Vou apresentar o AncientTales no meu computador. A duração é de dois minutos:
um minuto e meio para contextualizar e explicar a organização, 23 segundos de
demonstração e sete segundos para encerrar. A fala tem aproximadamente 190 palavras,
deixando espaço para trocar os slides e mostrar o jogo.

## Fluxo e tempo

| Tempo | Tela | Foco |
|---|---|---|
| 0:00–0:05 | 1. AncientTales | Nome e tema. |
| 0:05–0:25 | 2. Undertale | Inspiração, proposta e ferramentas. |
| 0:25–0:43 | 3–4. Objetos e responsabilidades | Herança e separação entre models, battle e ui. |
| 0:43–0:50 | 5–7. Mapas de arquivos e classes | Mostrar os grupos, sem enumerar os nomes. |
| 0:50–1:15 | 8–11. Armas e inimigos | Rascunhos, quatro minijogos e dez padrões de defesa. |
| 1:15–1:30 | 12–13. Fluxo e Agora, no jogo | Turnos, thread e fila; abrir a demonstração. |
| 1:30–1:53 | Jogo aberto | Resposta real no ACT e um ataque de defesa. |
| 1:53–2:00 | 14. Demonstração e conclusões | Aprendizado principal. |

## Fala final

### 0:00–0:05 • slide 1

Este é o AncientTales, meu jogo de batalhas inspirado em Undertale.

### 0:05–0:25 • slide 2

Undertale é um RPG em que dá para vencer lutando ou poupando os inimigos. Essa possibilidade me inspirou. No meu projeto, o jogador digita a própria fala, e a IA responde como o inimigo. Usei Python pela simplicidade e pygame-ce para controlar gráficos, teclado e áudio.

### 0:25–0:43 • slides 3 e 4

Modelei jogador, inimigos, itens e mochila como objetos. Inimigos herdam de Enemy; armas e poções, de Item. Separei os dados em models, as regras em battle e a interface em ui.

### 0:43–0:50 • slides 5 a 7

Estes diagramas mostram os arquivos e as classes agrupados por responsabilidade.

### 0:50–1:15 • slides 8 a 11

Os desenhos viraram quatro minijogos de ataque, e a precisão define o dano. Para defender, o jogador controla um coração. São três ataques do sapo, três dos gêmeos e quatro do mago.

### 1:15–1:30 • slides 12 e 13

O turno alterna entre ação e defesa. A conversa com o Gemini roda em outra thread e retorna por uma fila, mantendo a tela respondendo. Agora vou mostrar isso funcionando.

### 1:30–1:53 • jogo aberto

Aqui está uma resposta real da IA no ACT. Pelo F3, escolho um ataque para mostrar o coração desviando e a colisão causando dano.

### 1:53–2:00 • slide 14

Meu maior aprendizado foi separar as responsabilidades e integrar a IA sem travar o jogo.

## Sequência da demonstração

Antes da apresentação, vou abrir o jogo, escolher um inimigo e deixar uma resposta
real do ACT já recebida e legível. Não vou esperar uma chamada nova à API dentro
dos dois minutos.

1. Aos 1:30, alternar dos slides para o jogo e mostrar a resposta do ACT.
2. Abrir F3 e clicar no padrão CHUVA para iniciar uma defesa sem depender do sorteio.
3. Mover o coração e mostrar a colisão e a mudança no HP. O inspetor permite escolher
   o padrão; o ataque e o dano continuam sendo executados pelo jogo.
4. Aos 1:53, voltar ao slide 14 e dizer a frase de encerramento.

Se estiver atrasado, vou encurtar a passagem pelos mapas e pelos exemplos de ataque.
As ideias centrais são a inspiração, a organização por objetos e a conversa livre.
Os nomes de todos os arquivos e classes ficam nos diagramas como apoio às perguntas.

## Relações entre os objetos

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

Knight representa os dois cavaleiros em um encontro com vida compartilhada.
BattleController reúne jogador, inimigo e mochila. Heart representa o jogador
dentro da arena de defesa; a vida continua no modelo Player.

## Pontos para as perguntas

| Assunto | Explicação |
|---|---|
| Escolha do tema | As batalhas de Undertale permitem confrontar ou poupar; usei essa ideia para acrescentar diálogo livre e armas com minijogos diferentes. |
| Python e pygame-ce | Python organiza os objetos e a lógica; pygame-ce cuida da janela, dos eventos, dos desenhos, do tempo e do áudio. |
| Herança | Frog, Knight e Skeleton herdam de Enemy; Potion e Weapon herdam de Item. A base concentra características comuns. |
| Polimorfismo | Os minijogos herdam de PlayerAttack. O jogo chama as mesmas operações, como atualizar, desenhar e disparar, e cada arma executa seu comportamento. |
| Composição | O controlador reúne jogador, inimigo e mochila; a mochila guarda os objetos dos itens. |
| Separação de responsabilidades | models guarda os modelos; battle decide as regras do encontro; ui apresenta o estado e recebe a interação. |
| Loop do jogo | A cada frame, o programa processa eventos, atualiza o estado pelo tempo decorrido e desenha a tela. |
| Thread e fila | A thread espera a resposta da API. A fila entrega os dados ao loop principal, que atualiza a interface. A thread não desenha a tela. |
| Papel da IA | Gemini interpreta a personalidade e retorna uma resposta com SCORE. O controlador usa esse resultado nas regras de convencimento; a IA não altera diretamente a vida nem desenha a tela. |
| Dano | Cada minijogo produz uma precisão; o cálculo de dano considera essa pontuação e os valores da arma. |
| Gêmeos | Uma entidade representa a dupla. A personalidade inclui as duas vozes, a defesa da justiça e as discordâncias bobas. |
| F3 | Mostra os retângulos e atributos dos componentes e permite iniciar padrões de defesa para teste, sem editar atributos pelo inspetor. |
| Verificação | 130 testes offline, diagnóstico dos executáveis nas três plataformas e comparação visual local de 24 telas. As chamadas reais ao ACT são verificações separadas. |
| Entrega | Há pacotes Windows, Mac Intel e Mac Apple Silicon. Os pacotes Mac têm como alvo macOS 15 ou mais novo. As cópias enviadas diretamente ao professor incluem a configuração do ACT. |
| Limites | O foco é batalha e menus; não há lobby explorável nem salvamento de progresso. A conversa depende de internet e da API. |
| Desenvolvimento | Usei assistência de IA na implementação e na revisão. As decisões e o código precisam estar claros para eu explicar o que entreguei. |

## Preparação

- Ensaiar com cronômetro, incluindo as trocas de slide e a passagem para o jogo.
- Usar a sequência como apoio à fala, mantendo as ideias mesmo sem decorar cada palavra.
- Deixar PowerPoint e jogo abertos e conferir a fonte Determination nos slides.
- Preparar uma resposta real do ACT e conferir áudio e conexão antes de começar.
- Deixar a música baixa para não competir com a fala.
- Enviar os links de código e apresentação e o ZIP de entrega correspondente à máquina
  do professor. O pacote com a configuração pronta fica em dist/professor.
- Usar a versão atualizada, com AncientTales no menu e na barra da janela.

São quatorze slides principais e cinco de apoio, ocultos na apresentação: evolução
do projeto e uma ampliação de cada arma. O PDF inclui também esses apoios.
A apresentação fica em presentation/. Os slides de apoio ficam disponíveis para
as perguntas depois dos dois minutos.
