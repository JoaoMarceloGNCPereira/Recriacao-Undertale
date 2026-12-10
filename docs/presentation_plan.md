# Planejamento da apresentação

Vou apresentar no meu computador. Dois minutos, com os últimos trinta
segundos reservados à demonstração e ao encerramento. O foco é explicar a proposta, mostrar a
organização por objetos e demonstrar o diferencial do ACT.

## Ordem e tempo

| Tempo | Tela | Assunto |
|---|---|---|
| 0:00–0:03 | 1. Capa | Nome do projeto. |
| 0:03–0:23 | 2. Contexto | Undertale, motivação, Python e pygame. |
| 0:23–0:33 | 3. Herança | Personagens, itens e composição. |
| 0:33–0:41 | 4. Responsabilidades | models, battle, ui e ferramentas. |
| 0:41–0:46 | 5. Arquivos do jogo | Mapa dos 57 arquivos Python. |
| 0:46–0:49 | 6. Arquivos de apoio | Testes, recursos e documentação. |
| 0:49–0:55 | 7. Entidades completas | As 61 classes agrupadas por função. |
| 0:55–1:04 | 8. Armas | Rascunhos e capturas dos quatro minijogos. |
| 1:04–1:10 | 9. Sapo | Saltos, chuva e língua. |
| 1:10–1:16 | 10. Gêmeos | Rajadas, giratórias e fincadas. |
| 1:16–1:23 | 11. Mago | Ossos, cajado, feixes e energia. |
| 1:23–1:30 | 12. Fluxo | Turnos e espera pela IA. |
| 1:30–1:55 | 13. Jogo aberto | Conversa no ACT e um padrão de defesa. |
| 1:55–2:00 | 14. Demonstração e conclusões | Encerramento após voltar ao slide. |

## Abertura — 3 segundos

Este é o AncientTales, meu projeto inspirado em Undertale.

## Contexto — 20 segundos

Antes de entrar na implementação, vou situar a inspiração com uma captura real
de Undertale. O slide mostra quatro perguntas curtas: o que é Undertale, por que
o escolhi, por que Python e por que pygame. As respostas ficam na minha fala.

Vou relacionar o jogo original à minha proposta de batalhas com diálogo livre.
Assim, a escolha do tema e das ferramentas vem antes da explicação das classes.

## Entidades — 10 segundos

Modelei jogador, inimigos, itens e mochila. Os inimigos herdam de Enemy, e poções
e armas herdam de Item. O controlador reúne os objetos do encontro.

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

## Ferramentas e arquivos — 16 segundos

Usei Python com pygame-ce para gráficos, eventos e áudio, e a API Gemini para os
diálogos. Separei os modelos em models, as regras em battle e a interface em ui.
O controlador decide o que acontece; a interface apresenta o resultado.

Depois dos três blocos, vou passar pelos mapas completos do código e dos arquivos
de apoio. Não vou ler cada nome: os diagramas mostram como o trabalho foi dividido.
São 57 arquivos Python do jogo, contando os arquivos de inicialização dos pacotes.

## Todas as classes — 6 segundos

O diagrama seguinte reúne as 61 classes próprias, incluindo enums, estruturas de
dados, componentes da interface e ferramentas. As linhas indicam herança; os
grupos aproximam responsabilidades. Classes das bibliotecas e dos testes ficam
fora dessa contagem. Todos os componentes da coluna de interface usam verde.
As linhas continuam indicando herança, enquanto as cores aproximam componentes
da mesma área.

## Rascunhos e resultado — 28 segundos

Comecei desenhando os movimentos. Cada arma virou um minijogo próprio, e cada
inimigo ganhou padrões de ataque. Usei formas geométricas para manter o código
simples e facilitar os ajustes durante os testes. Um slide compara as quatro
armas. Os três seguintes separam as defesas por inimigo e mostram os sprites.

## Fluxo e desafio — 7 segundos

O turno alterna entre ação e defesa. A IA roda em outra thread para a tela
continuar respondendo. Uma fila entrega a resposta ao loop principal.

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

## Demonstração — 25 segundos

- 0–10 s: deixar aberta uma resposta real já recebida no ACT e mostrar a personalidade.
- 10–22 s: abrir F3 e selecionar CHUVA para demonstrar o coração desviando.
- 22–25 s: voltar ao slide de encerramento.

Fala durante a execução:

> Aqui a IA responde interpretando o personagem. Para mostrar a defesa sem
> depender do sorteio, escolho este padrão pelo modo de teste. O coração desvia,
> recebe dano por colisão e volta ao menu ao sobreviver.

Não vou depender de uma nova resposta da API durante a demonstração.
A conversa estará pronta antes de começar. O botão de teste é uma ferramenta
do próprio projeto, não uma simulação de resposta da IA.

## Conclusões — 5 segundos

O slide “Demonstração e conclusões” fica imediatamente depois de “Agora, no jogo”.
Vou encerrar com uma frase sobre o resultado e o aprendizado com a organização
por objetos.

## Preparação

- Ensaiar mirando 1min50s, deixando margem para as trocas de tela.
- Deixar slides e jogo abertos, sem instalar dependências durante a apresentação.
- Usar o código atual por run.bat.
- Conferir som e conexão antes de preparar a conversa do ACT.
- Usar o slide de evolução para comparar o início e o resultado.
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

O título é AncientTales, uma referência a Undertale.

Os slides finais ficam em presentation/. São quatorze slides
principais e cinco de apoio, ocultos na apresentação: evolução do projeto e uma
ampliação de cada arma. O PDF inclui também esses apoios. As falas e os tempos
ficam nas notas do PowerPoint.
