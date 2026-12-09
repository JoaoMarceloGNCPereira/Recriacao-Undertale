# Defesa e ataques inimigos

Esta etapa acrescenta dez padrões: três do sapo, três do cavaleiro e quatro
do esqueleto arquimago. Todos usam a mesma arena e o mesmo coração. Não há
dependências novas nem chamadas à IA para decidir movimento ou dano.

## Controles e turnos

Setas ou WASD movem o coração. No ataque do sapo saltitante, há gravidade:
esquerda/direita movem e cima/W/espaço saltam, apenas quando está no chão.
Nos outros nove padrões não há gravidade. Diagonais são normalizadas.

Cada defesa começa com 0,8 segundo de preparação e dura 8–9 segundos.
F3 e perda de foco pausam. Esc/botão direito não cancelam a defesa; após
derrota, permitem sair para escolher outro inimigo e começar com a vida cheia.

FIGHT passa à defesa após confirmar o resultado, exceto quando derrota o inimigo.
ACT passa à defesa depois de terminar a leitura de uma resposta que não convenceu
o inimigo. Erros de rede e rendição não provocam defesa. Equipar armas é livre.
Usar poções marca um turno gasto: ao sair da mochila, começa a defesa; é possível
usar mais de uma poção antes de sair. Isso mantém visíveis os avisos e o feedback
do inventário. Cancelar um ataque antes de disparar continua gratuito.

Após sobreviver, o jogo volta ao menu principal da batalha. A música continua.
MERCY encerra a batalha imediatamente quando a rendição está disponível.

## Padrões

| Inimigo / classe | Funcionamento |
|---|---|
| Sapo / `JumpingFrog` | Corpo verde com olhos, gravidade, saltos de força e direção sorteadas e rebote nas paredes. O coração também sofre gravidade. |
| Sapo / `FrogRain` | Gotas azuis nascem em posições e intervalos sorteados e aceleram para baixo. |
| Sapo / `FrogTongue` | Sapo sorteia uma lateral, acompanha a altura do coração e trava a mira. Linha amarela avisa por 0,55 s; a língua avança rapidamente e recolhe. |
| Cavaleiro / `SwordVolley` | Ondas de três ou quatro espadas percorrem a tela da esquerda para a direita. Faixas sorteadas deixam passagens vazias. |
| Cavaleiro / `SwingingSwords` | Duas espadas oscilam lentamente em pivôs laterais que também se movem verticalmente. Fase inicial varia por turno. |
| Cavaleiro / `EmbeddedSwords` | Seis ou sete espadas de 95–135 pixels nascem em bordas sorteadas, a cada 0,95 s. Após aviso de 0,7 s, atravessam a arena a 360 pixels/s até a parede oposta e ficam presas nela. Só o corpo da espada causa dano, não o trajeto já percorrido. |
| Esqueleto / `BoneTunnel` | Pares de ossos cruzam a arena a 155 pixels/s, com novos pares a cada 0,9 s. Direção sorteada; deslocamento entre aberturas limitado para manter um corredor navegável. |
| Esqueleto / `StaffBarrage` | Cajado acompanha horizontalmente o coração e dispara três rajadas de cinco projéteis, em leque com espaço entre eles. |
| Esqueleto / `MagicBeams` | Dois ou três feixes por onda, verticais, horizontais ou cruzados, em faixas distintas. Aviso amarelo por 0,85 s; feixes azuis ativos por 0,45 s. |
| Esqueleto / `SeekingEnergy` | Três esferas azuis perseguem com rastro translúcido. Velocidade desejada cresce de 70 a 190 pixels/s conforme a distância ao coração aumenta, atingindo o máximo a 260 pixels. A velocidade muda suavemente; uma quarta surge após 4,5 s. |

Os sprites fornecidos agora aparecem na região superior, e o sapo usa sua imagem
também nos saltos e na língua. Física e colisões permanecem iguais. Consulte
[sprites e gêmeos](enemy_sprites.md) para os arquivos e a escala.

## Código e responsabilidades

- `battle/defense/heart.py`: movimento, salto, limites e coração piscando.
- `geometry.py`: projétil circular, segmento e testes de contato.
- `pattern.py`: base dos padrões; atualiza projéteis e reúne obstáculos.
- `frog.py`, `knight.py`, `skeleton.py`: sequências específicas por inimigo.
- `round.py`: escolhe padrão diferente do anterior, preparação e temporização.
- `ui/defense_view.py`: painel, instruções e regiões fornecidas ao inspetor.
- `BattleController`: altera HP, decide derrota e controla os turnos.

Um padrão cria projéteis ou segmentos. Círculos usam distância ao coração;
espadas, ossos, língua e feixes usam a distância ao segmento mais próximo.
Não usamos a bounding box inteira de uma espada diagonal como área de dano.
Avisos têm `active=False`: são desenhados, mas ignorados na colisão.

`DefenseRound.update()` subdivide frames em passos de no máximo 1/120 s.
Isso reduz o risco de projéteis rápidos atravessarem o coração entre frames.
Somente o loop principal modifica vida; a IA continua em sua fila separada.

Cada contato causa `max(1, 3 - defense_bonus)` de dano. Após o contato, o coração
fica invulnerável por 0,9 s e pisca. HP nunca fica negativo. Ao zerar, o estado
vira `DEFEAT`, interrompendo a fase. Uma resposta atrasada do ACT não reabre a luta.

A aleatoriedade é local (`random.Random`) e pode receber uma semente nos testes.
Os tempos, velocidades, aberturas e comprimentos são valores iniciais para ajustar
após jogar. Os testes verificam regras e limites; o equilíbrio percebido exige
experimentar os padrões. Não há prova automática de que toda trajetória seja evitável.

## Verificação e apresentação

`tests/test_enemy_defense.py` exercita todos os padrões, tempo de término,
quantidade de objetos, escolhas sem repetição imediata, avisos sem dano,
gravidade exclusiva, salto, colisões diagonais, invulnerabilidade e derrota.
`tests/check_enemy_defense.py` salva as dez capturas em `artifacts/previews/`.

Na apresentação, abra F3 durante a defesa para congelar a cena e mostrar o
coração, a invulnerabilidade, a velocidade dos projéteis e os obstáculos ativos.
Os dez botões temporários nas laterais permitem iniciar qualquer padrão: clique
no nome e o jogo sai da pausa automaticamente, com uma nova defesa e HP cheio.
Quando o inimigo escolhido muda (ou a batalha acabou), começa um encontro novo.
No mesmo encontro, mochila e bônus são preservados. Os botões não aparecem nem
respondem fora do F3 ou fora da cena de batalha. Os objetos inspecionados
continuam sem edição: iniciar um teste é uma ação explícita desses botões.

`debug/attack_launcher.py` reúne os botões; `GameApp._launch_debug_attack()`
coordena o reinício. A suíte tem 119 testes, incluindo clique com janela escalada,
trajetória até a parede oposta e perseguição mais rápida quando distante.
Para reproduzir um padrão de forma controlada, veja o exemplo de `pattern_class`
e `random_source` no script de capturas; não precisa alterar a escolha normal.

Próximos ajustes: experimentar dificuldade, incluir sprites, revisar o custo
das poções por turno se desejado e preparar o executável.
