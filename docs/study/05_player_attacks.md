# 5. Os quatro minijogos e o cálculo de dano

## A separação que organiza FIGHT

```text
Weapon: dados da arma
 -> Backpack.attack_type: tipo selecionado
 -> create_attack(): cria a classe do minijogo
 -> PlayerAttack e subclasse: movimento e pontuação
 -> AttackResult: dados do resultado
 -> BattleController: aplica dano e desgaste
 -> AttackView: apresenta o resultado
```

O minijogo não precisa saber quanta vida o inimigo tem. A arma de inventário também
não precisa saber desenhar um ponteiro. Isso permite mudar a animação sem reescrever
as regras de HP.

## battle/attacks/base.py — funções comuns

### precision(distance, tolerance)

Retorna uma precisão entre zero e um:

```python
max(0.0, min(1.0, 1 - abs(distance) / tolerance))
```

Com tolerância 20: distância zero dá 1; distância 10 dá 0,5; distância 20 ou maior dá 0.
`abs()` trata os dois lados igualmente. O clamp impede pontuação negativa.
O contrato interno pressupõe tolerância positiva; não há validação genérica para
tolerância zero.

### reflected_position(start, speed, elapsed, lower, upper)

Calcula uma posição que vai e volta entre limites usando uma onda triangular.
O período espacial é duas vezes o intervalo. O módulo encontra a fase:
na primeira metade ela avança; na segunda é refletida.

Diferente de “somar velocidade e inverter se passou da parede”, calcula diretamente
a posição a partir do tempo total. Um frame longo não precisa descobrir quantos
rebotes ocorreram naquele intervalo. A função pressupõe upper maior que lower.

### PlayerAttack

Base comum para entrada, tempo e resultado:

- `elapsed`: tempo da tentativa.
- `fired`: se o disparo já começou.
- `result`: None até terminar.
- `held_keys`: conjunto de teclas atualmente pressionadas.
- `time_limit`: cinco segundos para decidir o disparo.
- `shot_count`: um normalmente; três no cajado.

`handle_event()` mantém o conjunto com KEYDOWN/KEYUP e aceita confirmação nova.
O clique só dispara se ocorrer dentro da arena. `release_controls()` evita tecla presa.

`update(dt)` divide o tempo em passos de no máximo 1/120 s. Cada passo chama o
movimento específico. Se o jogador não disparou no prazo, conclui com zeros.
Um projétil já lançado pode terminar seu voo depois desse limite.

`finish(*scores, target_hits=())` limita as pontuações, cria AttackResult e só aceita
a primeira conclusão. `*scores` recebe quantidade variável de pontuações.

`fire()`, `update_motion()` e `draw()` levantam NotImplementedError na base.
Não é uma classe abstrata formal de abc, mas as subclasses precisam substituir
esses métodos para funcionar. `debug_regions()` fornece dados comuns ao F3.

**Polimorfismo real:** AttackView chama attack.update() e attack.draw() sem ter
um bloco diferente de UI para cada arma. O comportamento específico vem da classe
instanciada.

## battle/attacks/factory.py

`create_attack(weapon_type, rect)` associa sword, bow, axe e staff às quatro classes
e instancia a correspondente. A arma equipada escolhe o tipo, não o inimigo.

Um tipo desconhecido produz KeyError neste registro. A espada padrão é escolhida
antes, pela mochila, quando não há equipamento utilizável; a factory não faz
fallback genérico para qualquer texto inválido.

## battle/attacks/result.py — AttackResult

Dataclass frozen: os campos do resultado não devem ser reatribuídos depois de criado.

`scores` contém uma pontuação por projétil/tentativa.
`accuracy` é a média, contando erros como zero.
`target_hits` registra os índices de alvos atingidos pelo cajado, com None para erro.

`distinct_targets` usa um conjunto para contar alvos diferentes.
`target_bonus` calcula `max(0, quantidade - 1) * 0.1`: um alvo não dá bônus;
dois dão 10%; três dão 20%. Repetir o mesmo alvo não aumenta o bônus.

Apesar de a ideia inicial falar em somar três tiros, **o cálculo atual usa a média
das três precisões** para definir o dano de um ataque, com o bônus de diversidade.
Não aplica três vezes o dano inteiro da arma. A coleção de scores precisa ser
não vazia para calcular a média; as sessões normais garantem isso.

## battle/attacks/sword_attack.py — SwordAttack

Um ponteiro com desenho geométrico de espada atravessa horizontalmente a faixa,
indo e voltando a 260 pixels lógicos/s.

`update_motion()` usa reflected_position. `fire()` congela a tentativa e mede
a distância horizontal ao centro, com tolerância correspondente à meia faixa útil.
`draw()` mostra a barra e as zonas; a fórmula é contínua, não uma tabela discreta
de dano para cada cor. `debug_regions()` acrescenta o ponteiro ao inspetor.

As zonas ajudam a enxergar o centro. A região verde é estreita; dano “perfeito”
é decidido pela precisão calculada, com limite de 0,95 nas regras.

## battle/attacks/bow_attack.py — BowAttack

A mira é controlada por setas/WASD, não pelo movimento do mouse.
O clique interno ainda pode confirmar, porque isso vem da base.

O alvo escolhe um destino aleatório dentro das margens a cada 0,45 s e anda na
direção dele com velocidade limitada. Não teleporta a cada frame.
A mira controlada pelo teclado recebe drift, uma oscilação adicional suave.

`update_aim()` soma posição controlada e drift e limita à arena.
`update_motion()` troca destinos, move o alvo, aproxima o drift do destino e move
a mira. Direção diagonal é normalizada para não aumentar a velocidade.

A aproximação `drift += (destino - drift) * min(1, 5 * dt)` reduz a diferença aos
poucos. O fator máximo um evita ultrapassar o destino por um passo muito grande.

`fire()` copia o ponto **que está desenhado**, já incluindo a oscilação, e calcula
a distância ao centro do alvo. A tolerância é o raio 25.
`impact` mantém o ponto congelado para apresentar o resultado.
`draw()` e `debug_regions()` mostram alvo e mira.

O alvo pode usar a arena disponível, com margem para seu raio. Não existe uma regra
que o mantenha sempre perto do centro da tela.

## battle/attacks/axe_attack.py — AxeAttack

Antes de lançar, W/S ou cima/baixo alteram a altura do machado. O alvo na direita
oscila verticalmente de forma determinística.

`fire()` marca que começou o voo. Depois disso, a altura de lançamento não muda.
O machado avança a 420 pixels/s e o desenho gira a 720 graus/s.
O alvo continua se movendo: a precisão é medida **na chegada**, não no lançamento.

`update_motion()` limita a ponta à coordenada do alvo ao alcançá-lo e calcula
a diferença vertical, com tolerância de 22 pixels. A rotação é visual; não existe
uma simulação de colisão da lâmina girando contra o alvo.

`draw()` usa uma Surface transparente com haste e polígono; `transform.rotate()`
cria a imagem girada e seu centro é mantido na posição do machado.
`debug_regions()` expõe arma e alvo.

**Por que exige antecipação:** se o voo leva aproximadamente um segundo, acertar
a altura onde o alvo estava no começo não garante acertar onde estará ao final.

## battle/attacks/staff_attack.py

### MagicTarget e MagicProjectile

São dataclasses: MagicTarget guarda posição, raio, origem do movimento, velocidade
e flash. MagicProjectile guarda Vector2 de posição e velocidade, score, conclusão
e índice do alvo atingido. São dados de sessão, não itens da mochila.

### StaffAttack

Cria cinco alvos em alturas diferentes. Os mais altos/distantes têm raio horizontal
maior. Cada um vai e volta horizontalmente com velocidade e direção próprias.

Antes de disparar, o cajado move na horizontal. `fire()` cria uma única rajada com
três projéteis, velocidades horizontais −40, 0 e +40 e velocidade vertical −155.
Portanto, o espaçamento vem da abertura lateral, não de três disparos separados
por um timer.

`update_motion()` avança alvos e projéteis. Quando todos terminam, reúne os três
scores e índices em AttackResult.

`_advance_projectile()` compara a posição anterior e atual. Se cruzou a altura de
um alvo, calcula por interpolação o x exato daquele cruzamento. Isso evita passar
de um lado para o outro de uma linha fina sem detectar contato em um frame.

Os alvos são percorridos de baixo para cima, pois o projétil está subindo.
O primeiro alvo tocado absorve o tiro; ele não perfura vários alvos. Um tiro pode
errar um alvo inferior e atingir outro mais alto. A precisão usa distância
horizontal ao centro, dentro do raio horizontal do alvo.

`draw()` usa elipses, círculos e linhas. `debug_regions()` inclui cajado, cinco alvos
e os projéteis existentes.

## battle/damage.py — calculate_attack_damage()

A fórmula separada das animações é:

```text
se precisão <= 0: dano = 0
base = mínimo + (máximo - mínimo) * precisão + bônus de força
multiplicador = multiplicador da arma se precisão >= 0,95; senão 1
dano = max(0, round(base * multiplicador * (1 + bônus de alvos)))
```

Sem arma, mínimo 6, máximo 12 e multiplicador perfeito 2.

Exemplos sem bônus de força/alvos:

| Situação | Conta | Dano |
|---|---|---:|
| Espada padrão, precisão 0 | Erro retorna antes da fórmula | 0 |
| Espada padrão, precisão 0,5 | 6 + 6 × 0,5 | 9 |
| Espada padrão, precisão 1 | 12 × 2 | 24 |
| Arco, precisão 1 | 10 × 3 | 30 |
| Cajado, precisão 1 e três alvos distintos | 14 × 1,5 × 1,2 | 25 após round |
| Machado, precisão 1 | 16 × 2 | 32 |

Durabilidade não reduz progressivamente esse dano. Ela permite usar a arma enquanto
for positiva e cai depois de cada tentativa concluída. O controlador limita HP a
zero e limita o número mostrado de dano à vida que o inimigo ainda tinha.
