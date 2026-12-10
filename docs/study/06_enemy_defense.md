# 6. Coração, física, colisões e dez padrões inimigos

## battle/defense/heart.py — Heart

**Papel:** representar posição e movimento do jogador na arena. HP pertence a Player.

`handle_event()` mantém um conjunto de teclas e aceita salto quando a gravidade
está ativa e o coração está no chão.

No movimento livre, a direção é um Vector2. Normalizar divide pelo comprimento:
andar na diagonal não fica aproximadamente 1,41 vez mais rápido. O teste de vetor
não nulo evita normalizar (0, 0).

Na fase com gravidade, o eixo x continua controlado pelo jogador; y usa velocidade
vertical. Como y cresce para baixo na tela, gravidade é positiva e impulso do salto
é negativo.

```text
velocidade_vertical += gravidade * dt
posição += velocidade * dt
```

É uma integração numérica simples, com passos pequenos, não um motor físico completo.
Velocidade livre é 145, gravidade 650 e impulso do salto 245.
A posição é limitada à arena considerando raio de colisão 5.

`invulnerability` é reduzido em update. Depois de contato válido, DefenseRound o
define para 0,9 s. `draw()` pisca o desenho nesse intervalo. O polígono visível do
coração é um pouco maior que o círculo usado para colisão; não é colisão pixel a pixel.

## battle/defense/geometry.py

### touches_segment()

Calcula o contato entre um círculo e uma linha com espessura.
Projeta o ponto sobre o segmento:

```text
t = clamp(dot(ponto - início, direção) / comprimento², 0, 1)
ponto_mais_próximo = início + t * direção
contato se distância <= raio_do_coração + espessura/2
```

O clamp limita a projeção às pontas. Se a linha tem comprimento zero, usa sua origem
sem dividir por zero. Diferente de um retângulo envolvente, isso funciona para uma
espada diagonal sem considerar todo o espaço vazio ao redor como dano.

### Segment

Dataclass com início, fim, largura, cor e active.
Aviso tem active=False: pode ser desenhado, mas não deve causar dano.
`draw()` desenha a linha correspondente.

### Projectile

Guarda posição, velocidade, aceleração, raio, cor, idade e rastro opcional.

`update()` acumula idade, guarda cópia da posição no rastro, integra velocidade
e posição. O rastro mantém no máximo 32 pontos. É um limite por atualizações,
não uma garantia de duração fixa em segundos em qualquer uso do objeto.

`draw()` cria uma Surface com alpha, desenha o rastro translúcido e copia na tela.
Depois desenha o corpo. O rastro é visual e não acrescenta novas áreas de dano.

### draw_sword()

Desenha a lâmina sobre o segmento e uma guarda perpendicular obtida pela rotação
de 90 graus da direção. O contato usa o segmento definido pelo padrão, não uma
imagem de espada com máscara de colisão própria.

## battle/defense/pattern.py — DefensePattern

**Papel:** infraestrutura comum para obstáculos.

Padrão base: duração 8 s, dano 3 e gravidade desligada.
Guarda arena, gerador aleatório, tempo, projéteis e segmentos.

`update()` avança tempo/projéteis, remove os velhos ou muito externos e limpa a lista
de segmentos. Chama então `step()` da subclasse para reconstruir linhas daquele instante.
Segmentos são geometria recalculada; as informações persistentes ficam no padrão.

`segment()` converte pontos para Vector2 e registra um Segment.
`collides()` verifica se qualquer círculo ou segmento ativo toca o coração.
Usa `any()`: vários obstáculos em contato não aplicam dano várias vezes nessa chamada.
`draw()` desenha os objetos. `step()` na base levanta NotImplementedError.

Limpar segmentos por frame não faz as espadas fincadas desaparecerem: EmbeddedSwords
mantém seus trajetos e reconstrói as mesmas lâminas paradas depois da chegada.

## battle/defense/round.py — PATTERNS e DefenseRound

PATTERNS associa três classes ao sapo, três aos gêmeos e quatro ao esqueleto.

O construtor remove da seleção o nome do padrão anterior e sorteia entre os restantes.
É aleatório, mas evita repetição imediata. Um padrão explícito permite teste por F3.
Um random_source com semente conhecida permite reproduzir um teste.

Cria o padrão e Heart conforme `gravity_enabled`. Uma chamada inicial step(0)
permite apresentar obstáculos que já existem na preparação.

`update(dt, on_hit)` divide o tempo em passos de até 1/120 s. Durante os primeiros
0,8 s mostra a introdução; depois atualiza Heart e padrão e testa contato.

Se não há invulnerabilidade e existe contato, define 0,9 s de proteção e chama o
callback on_hit. Esse callback chega ao controlador, que aplica a redução de vida.
Se o jogador morreu, a sessão termina; também termina depois de introdução + duração.

Passos pequenos reduzem o risco de atravessar obstáculos rápidos entre dois frames.
Isso não equivale a um sistema universal de colisão contínua para toda geometria.

## battle/defense/frog.py

### JumpingFrog — 8 s

Sapo e coração sofrem gravidade. O sapo possui posição e velocidade, rebate na lateral
invertendo x e, ao tocar o chão, sorteia direção e impulso do salto.
A aceleração vertical é 650, e os impulsos variam para criar saltos diferentes.

`collides()` usa distância entre centros e soma dos raios.
`draw()` usa EnemySprite em um quadro 32×32; se a figura não carregar, usa bola verde.
O tamanho visual continua uma aproximação da colisão circular.

### FrogRain — 8 s

O coração tem movimento livre. Gotas surgem com x sorteado e intervalo de 0,16–0,26 s,
começam com velocidade vertical 30 e recebem aceleração vertical 155.
A gravidade pertence às gotas, não ao coração neste padrão.

### FrogTongue — 8,5 s

Sorteia lado do sapo e usa estados internos:

| Fase | O que acontece |
|---|---|
| tracking | Segue a altura do coração por cerca de 0,9 s, com velocidade limitada. |
| warning | Trava a altura e mostra uma linha sem dano por 0,55 s. |
| strike | Estende rapidamente a língua; fase de 0,22 s. |
| retract | Recolhe por 0,3 s e reinicia o ciclo. |

A extensão chega ao máximo em cerca de 0,07 s. Língua usa Segment de largura 7.
O corpo do sapo também causa contato. O aviso não é dano e a mira não segue o jogador
durante o golpe: isso deixa uma oportunidade de reação.

## battle/defense/knight.py

### SwordVolley — 8 s

A cada 2,3 s, sorteia três ou quatro das seis faixas verticais de lançamento.
Espadas horizontais avançam da esquerda para a direita a 145 pixels/s.
Faixas não escolhidas deixam passagens. As posições iniciais variam.

A lista de espadas mantém as posições; a cada step cria os segmentos usados para
desenhar e colidir. Espadas externas são removidas.

### SwingingSwords — 8 s

Duas espadas têm pivôs nas laterais. A altura do pivô e o ângulo usam seno do tempo
com uma fase inicial sorteada. Isso produz ida e volta suave e os lados são opostos.

O segmento da lâmina tem comprimento 205. Não há corpo rígido, inércia ou motor de
juntas: é uma posição e uma direção calculadas por trigonometria.

### TravelingSword

Dataclass com origem, destino, instante de nascimento e comprimento da lâmina.
Armazena a trajetória para que ela não seja sorteada novamente a cada frame.

### EmbeddedSwords — 9 s

Sorteia seis ou sete espadas, com 95–135 pixels de comprimento.
Elas nascem nas quatro bordas, escolhem ponto na parede oposta e avisam por 0,7 s.

Depois a ponta percorre a direção fixa a 360 pixels/s. A distância é limitada ao
comprimento do trajeto; ao chegar, deixa de aumentar. A cauda fica atrás da ponta,
então parte da lâmina continua dentro da arena, presa à parede.

O intervalo entre novos lançamentos é 0,95 s. A linha de aviso não causa dano;
a espada em voo e a espada parada continuam causando contato.
Não são teletransportadas diretamente para a parede.

## battle/defense/skeleton.py

### BoneTunnel — 9 s

Pares de segmentos formam portas: um osso vem do teto, outro do chão.
O vão tem aproximadamente 78 pixels e sua altura varia em passos aleatórios limitados,
mantendo margem das bordas. Novas portas surgem a cada 0,9 s e andam a 155 pixels/s,
para a esquerda ou direita sorteada no começo.

Coração não sofre gravidade. Os círculos nas pontas dão aparência de osso; os
segmentos e sua espessura representam a colisão principal.

### StaffBarrage — 8,5 s

Um cajado na base acompanha o x do coração com um deslocamento sorteado e velocidade
máxima de 85. Dispara exatamente três rajadas de cinco projéteis.

Os ângulos −56, −28, 0, 28 e 56 graus abrem espaço para desvio. O primeiro disparo
ocorre perto de 1,1 s e os seguintes têm intervalos sorteados de 1,7–2 s.
Um anel amarelo indica proximidade do disparo.

### MagicBeams — 9 s

Ondas a cada dois segundos têm dois ou três feixes horizontais/verticais.
A combinação é sorteada; faixas diferentes são escolhidas sem repetição dentro
da mesma orientação, com pequena variação na posição.

Primeiro há aviso fino por 0,85 s, sem dano. Até a idade 1,3 s, o feixe ativo
tem largura 24. Depois deixa de ser construído até a próxima onda.
A geração de feixes não os coloca em todo lugar ao mesmo tempo.

### SeekingEnergy — 9 s

Começa com três esferas e acrescenta uma quarta após 4,5 s. O reforço usa o canto
superior mais distante do coração entre dois candidatos.

A direção desejada aponta para o coração. A velocidade desejada varia de 70 a 190
conforme a distância, chegando ao limite com distância de 260.
A velocidade atual se aproxima dessa desejada com fator limitado por `dt * 2.8`.

Isso significa perseguição com curva suave, não teletransporte nem velocidade
instantânea infinita. Longe, a esfera quer acelerar mais; perto, reduz a velocidade
desejada. O rastro azul é translúcido e não causa dano adicional.

## O que a aleatoriedade muda

A escolha do padrão muda, e vários padrões também sorteiam posições, fase ou
intervalos internamente. Nem todo movimento precisa sortear números em cada frame:
trajetórias determinísticas depois de um sorteio inicial são mais legíveis e testáveis.

Aleatoriedade não prova que toda combinação é perfeitamente balanceada ou sempre
evitável. Há passagens e avisos projetados para permitir reação, mas balanceamento
também depende de testar jogando.
