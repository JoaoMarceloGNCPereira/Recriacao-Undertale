# Ataques do jogador: guia de estudo e apresentação

O jogador agora pode atacar com espada, arco, machado e cajado. O inimigo perde
vida e pode ser derrotado. A etapa seguinte também foi implementada:
[defesa e ataques inimigos](enemy_defense.md). Depois do ataque vem a defesa.

## 1. O caminho da entrada até o dano

1. `BattleController.select_action("FIGHT")` registra a arma da tentativa e muda
   o estado para `PLAYER_ATTACK`.
2. `BattleScreen` abre `AttackView`, que escolhe o minijogo pela fábrica.
3. O loop encaminha eventos, atualiza com `dt` e desenha normalmente.
4. O minijogo produz um `AttackResult`: precisão, sem alterar HP.
5. `BattleController.resolve_attack()` calcula dano e desgaste uma única vez.
6. Em `ATTACK_RESULT`, a tela mantém o ponto atingido e mostra o resultado.
7. Após 0,65 segundo, Enter, espaço, clique, Esc ou botão direito permitem
   continuar. Se o inimigo ficou sem HP, aparece a vitória por combate.

Não usamos `sleep()` para as animações. O tempo é acumulado nas atualizações,
deixando a janela responsiva. Selecionar FIGHT não dispara: exige outra entrada.

## 2. Organização e herança pequena

| Arquivo | Responsabilidade |
|---|---|
| `battle/attacks/base.py` | Entrada comum, tempo limite, passos de atualização e precisão. |
| `battle/attacks/sword_attack.py` | Espada percorrendo a faixa. |
| `battle/attacks/bow_attack.py` | Mira pelo teclado, oscilação e alvo aleatório. |
| `battle/attacks/axe_attack.py` | Lançamento giratório e alvo vertical previsível. |
| `battle/attacks/staff_attack.py` | Cinco alvos, três projéteis e seus acertos. |
| `battle/attacks/factory.py` | Dicionário que escolhe a classe pelo tipo da arma. |
| `battle/attacks/result.py` | Resultado imutável: pontuações e alvos atingidos. |
| `battle/damage.py` | Fórmula de dano, sem desenho nem rede. |
| `ui/attack_view.py` | Painel, instruções, leitura do resultado e recorte. |
| `battle/controller.py` | Vida, equipamento, desgaste e vitória. |

`PlayerAttack` fornece as partes comuns. As quatro subclasses definem `fire()`,
`update_motion()` e `draw()`. Essa é a aplicação de herança e polimorfismo:
a interface pode atualizar qualquer uma delas sem conhecer todos os seus detalhes.
Não há motor de física ou sistema genérico de animação.

`MagicTarget` e `MagicProjectile` são dataclasses pequenas: agrupam os dados
dos alvos e dos projéteis, com nomes explícitos. `AttackResult` usa `frozen=True`
porque representa um resultado pronto, que não deve mudar depois de aplicar dano.

## 3. Coordenadas, tempo e colisões

`BattleLayout.attack_panel` reaproveita `Panel`. O interior reserva uma faixa
para o título, uma arena e uma faixa para os controles. A arena tem um `Rect`.
Todas as posições usam coordenadas lógicas de 640 × 480; `Viewport` amplia o
desenho inteiro. As armas não dependem da resolução física do monitor.

Velocidade é medida em pixels lógicos por segundo. O deslocamento é
`velocidade * dt`. Na base, frames demorados são divididos em passos de no máximo
1/120 segundo. Isso mantém a detecção de projéteis consistente em diferentes FPS.

O desenho usa `surface.set_clip()` e restaura o recorte depois. Essa função
limita o desenho; os limites de movimento e a detecção de acerto são regras
separadas. Um projétil fora da arena não pode ficar aparecendo sobre o menu.

F3 e perda de foco pausam as atualizações. Ao pausar, limpamos as teclas
pressionadas para evitar movimento preso quando o evento KEYUP se perde.

## 4. Espada

A espada vai e volta horizontalmente com velocidade constante de 260 pixels/s.
Enter, espaço ou clique dentro da arena confirmam. O centro da faixa representa
precisão máxima. Distância até o centro reduz a pontuação proporcionalmente.
O resultado congela a espada no ponto escolhido e mostra uma marca de golpe.

`reflected_position()` transforma o deslocamento em um movimento de ida e volta,
usando o resto da divisão por duas vezes o tamanho do percurso. A primeira
metade avança; a segunda volta. Não há sorteio.

## 5. Arco: versão ajustada após experimentar

A mira usa setas ou WASD; não segue mais o mouse. Enter/espaço dispara.
O clique dentro da arena também confirma, mas não define a posição do acerto.

Há duas posições: `aim_position`, guiada pelo teclado, e `aim`, a posição real
depois de somar `drift`. A posição desenhada é a mesma usada no cálculo.
Diagonal é normalizada para não mover mais rápido que os eixos separados.

O alvo sorteia destinos internos e se aproxima com velocidade limitada.
O desvio também sorteia destinos, mas se aproxima suavemente deles. Não
sorteamos uma posição da mira a cada frame, o que causaria tremedeira abrupta.

Parâmetros atuais: movimento da mira 185 pixels/s, alvo 85 pixels/s, desvio de
até 28 pixels horizontais e 20 verticais, novo destino a cada 0,45 segundo.
O alvo tem raio 25. Distância ao centro define a precisão. Não há tempo de voo:
a posição do disparo determina o acerto imediatamente.

## 6. Machado

W/S ou cima/baixo ajustam a altura; Enter/espaço lança. A altura fica fixa no
voo. A imagem é desenhada com linhas e um polígono, depois girada pelo Pygame.

O alvo sobe e desce a 140 pixels/s, com meia-altura de 22 pixels. O machado
viaja a 420 pixels/s. Esses valores foram ajustados para exigir mais antecipação.
O acerto é calculado quando ele cruza a linha do alvo, usando a altura atual
do centro, não a altura no momento do lançamento. Não aplicamos gravidade.

## 7. Cajado e bônus por variedade

A/D ou esquerda/direita movem o cajado. Enter/espaço dispara três projéteis
azuis, com velocidades horizontais de -40, 0 e +40 e vertical de -155 pixels/s.
A abertura foi ampliada após o primeiro teste. São cinco alvos em alturas
diferentes, maiores quanto mais distantes do cajado. Eles se movem horizontalmente.

Para simplificar, cada alvo tem uma linha horizontal de impacto na altura de seu
centro. Ao cruzar essa linha dentro da largura da elipse, o projétil é absorvido.
O código verifica os alvos de baixo para cima: quem passou ao lado de um pode
atingir outro mais alto. O alvo permanece disponível para outros projéteis.

Cada projétil recebe de 0 a 1. A precisão final é a soma dividida por três,
incluindo os erros como zero. O resultado só termina quando os três se resolvem.
Guardamos também o índice de cada alvo atingido:

| Alvos diferentes atingidos na mesma rajada | Bônus de dano |
|---|---|
| Zero ou um | Sem bônus |
| Dois | +10% |
| Três | +20% |

Acertar três vezes o mesmo alvo mantém as três pontuações, mas não gera bônus
de variedade. O resultado mostra as pontuações individuais e o bônus aplicado.

## 8. Fórmula, equipamento e durabilidade

Erro total causa zero, mesmo com poção de força. Em um acerto:

```text
base = dano mínimo + (dano máximo - dano mínimo) * precisão + bônus de força
dano = arredondar(base * multiplicador de precisão * (1 + bônus de alvos))
```

Precisão de 95% ou mais ativa o `damage_multiplier` já existente na arma.
Nas demais, o multiplicador é 1. Sem arma, usamos dano mínimo 6, máximo 12 e
multiplicador perfeito 2. Por exemplo: 50% dá 9; 100% dá 24, antes de bônus.
O valor exibido é o HP realmente retirado, limitado à vida restante do inimigo.

`hit_chance` e `critical_chance` continuam nos modelos para preservar os dados,
mas não são sorteados: não queremos anular um acerto visual por azar. O cajado
usa sua precisão média para a regra de 95%, e depois aplica o bônus de variedade.

A arma usada é registrada no início da tentativa. Uma tentativa concluída
consome 5% da durabilidade máxima, mesmo se errar ou esgotar o tempo. Cancelar
antes do disparo não gasta. Ao quebrar, a arma permanece na mochila e é
desequipada; o próximo ataque usa a espada padrão. Esses números são iniciais
de balanceamento e podem ser ajustados depois de jogar.

## 9. Vida compartilhada com ACT, sem exigir IA para lutar

Antes, o inimigo era criado somente na primeira mensagem. Agora o controlador
cria o inimigo ao abrir a batalha e passa o mesmo objeto ao `ActConversation`.
`Enemy.chat_client` virou uma propriedade que cria o cliente apenas ao acessá-lo.
Assim, escolher uma batalha e usar FIGHT não precisa de chave nem conexão.

Ao enviar ACT, copiamos o HP atual e máximo para os argumentos da thread.
A resposta recebe esse retrato da vida; apenas o loop principal aplica dano.
Uma resposta atrasada não reabre uma batalha encerrada nem restaura vida.
Vitória por combate e vitória por misericórdia possuem mensagens diferentes.

## 10. Como demonstrar e verificar

1. Abra `run.bat`, escolha um inimigo e ataque sem arma com a espada padrão.
2. Compare um golpe longe do centro com outro perto dele.
3. Abra ITEMS, equipe o arco e mostre mira por teclado e oscilação.
4. Equipe o machado e explique por que é necessário antecipar o alvo.
5. Equipe o cajado e mostre as pontuações dos três tiros e o bônus de variedade.
6. Abra F3: o ataque pausa e revela arena, arma, alvos ou projéteis.
7. Mostre o HP do inimigo, o desgaste na mochila e a vitória por combate.

Os testes em `tests/test_player_attacks.py` verificam precisão, limites,
colisões, bônus por alvos, entrada, cancelamento, pausa, desgaste, vitória e
integração com o ACT. A suíte completa tem 101 testes, sem usar rede.
`tests/check_player_attacks.py` gera cinco capturas em `artifacts/previews/`.
A referência visual local foi atualizada porque FIGHT mudou intencionalmente.

Ainda faltam: coração controlável, projéteis inimigos, dano e invulnerabilidade
do jogador, derrota, padrões por inimigo e integração dos turnos. Os sprites
dos inimigos também continuam como placeholders nesta etapa.
