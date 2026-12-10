# 10. Conceitos e perguntas que ligam os arquivos

## Um vocabulário ligado ao código

| Conceito | Onde aparece | Significado neste projeto |
|---|---|---|
| Classe | Enemy | Descreve atributos e operações de um tipo de inimigo. |
| Instância | Frog() | Um objeto com vida e histórico próprios. |
| Herança | Frog(Enemy) | Especializa uma base comum. |
| Composição | Button contém Panel | Usa outro objeto como parte de sua implementação. |
| Polimorfismo | PlayerAttack e subclasses | A mesma chamada de atualização/desenho executa comportamentos diferentes. |
| Property | durability_ratio | Calcula um valor no acesso com sintaxe de atributo. |
| Enum | Scene e BattleState | Nomeia opções válidas em vez de usar números sem significado. |
| Dataclass | AttackResult, MenuCommand | Gera código repetitivo para objetos que representam dados. |
| Callback | DefenseRound.update(..., on_hit) | Recebe uma função a chamar quando existe contato. |
| Cache | FontCache, EnemySprite | Reaproveita um recurso já preparado. |
| Injeção de dependência | act_conversation recebido por GameApp | Permite passar uma conversa controlada no teste em vez de criar a real. |
| Factory | ItemFactory e create_attack | Centraliza a criação do tipo apropriado. |
| Estado | ACT_WAITING | Define como interpretar entrada e o que atualizar/desenhar. |
| Frame | Uma passagem pelo loop | Processar eventos, atualizar e apresentar uma imagem. |
| dt | Segundos desde o tick | Permite calcular movimento pelo tempo decorrido. |

Não é necessário afirmar que usei um framework MVC completo. A separação entre modelos,
regras e apresentação se aproxima dessa ideia, mas há escolhas práticas próprias.
Por exemplo, Enemy conhece o adaptador de conversa, e as classes geométricas usam
Vector2 do Pygame.

## Perguntas e respostas sustentadas pelo código

### 1. Onde o programa começa?

No main de Main.py. O BAT só prepara o ambiente antes. Main.py cria GameApp,
que executa o loop.

### 2. Qual é o arquivo mais importante?

Não há um único arquivo que faça tudo. Para entender o fluxo, começo por game.py;
para entender regras, battle/controller.py; para ver a ligação com a tela,
ui/battle_screen.py. Cada um tem uma responsabilidade diferente.

### 3. Por que tantas pastas?

Agrupam assuntos para localizar mudanças: modelos, regras, interface, áudio,
IA e testes. O objetivo é reduzir mistura de responsabilidades, não maximizar
a quantidade de arquivos. Algumas partes pequenas poderiam continuar juntas;
a divisão escolhida favorece estudar e modificar as mecânicas separadamente.

### 4. Por que não colocar cada minijogo inteiro no loop principal?

O loop deve continuar o mesmo. Os minijogos implementam um contrato comum, devolvem
AttackResult e podem ser testados isoladamente. Se tudo estivesse no loop,
entrada, movimento, desenho e HP se misturariam em blocos de cada arma.

### 5. Por que Player e Heart são diferentes?

Player guarda a vida e os bônus do encontro. Heart existe durante uma defesa,
com posição, teclas e invulnerabilidade. Encerrar a arena descarta a movimentação
sem criar outra vida do jogador.

### 6. Por que Weapon e SwordAttack não são a mesma classe?

Weapon é o objeto de inventário com dano e durabilidade. SwordAttack é uma tentativa
interativa temporária, com ponteiro e precisão. Equipar não cria permanentemente
uma animação; FIGHT cria a sessão adequada.

### 7. A IA controla a batalha inteira?

Não. Interpreta o inimigo e avalia convencimento. O código calcula dano, consumo,
colisão, vida, condições de vitória e desenho. A IA não decide onde uma gota vai cair.

### 8. O score é confiável como uma regra matemática?

É uma saída do modelo, não uma medição objetiva local. Extraio a tag e limito o valor.
A avaliação pode variar e o prompt não é uma garantia inviolável. A integração usa
esse resultado nas condições explícitas do jogo.

### 9. Por que a interface não trava durante o ACT?

A espera da API acontece em outra Thread. O loop segue processando eventos e desenhando.
A Queue permite recolher a resposta sem esperar no get. Não usei input() dentro
do loop gráfico.

### 10. A fila é necessária ou é enfeite?

Ela separa o worker que produz dados do loop que consome e altera a interface.
Usar get_nowait evita bloquear. A fila de cada encontro também evita entregar
uma resposta antiga diretamente a outra batalha.

### 11. O que acontece se não houver internet?

O worker captura a exceção, coloca um resultado de erro na fila e a UI permite
ler e tentar novamente. O restante do jogo pode ser aberto sem iniciar uma conversa.
Isso não significa que o ACT consegue gerar uma resposta real offline.

### 12. E se sair enquanto a IA responde?

Voltar não cancela automaticamente o pedido. Na mesma batalha, a resposta pode ser
guardada para depois. Num encontro novo, há outro controlador e outra conversa;
a resposta da instância anterior não muda essa nova batalha.

### 13. Os gêmeos são dois inimigos independentes?

Não: uma instância Knight representa o encontro da dupla. Duas vozes no diálogo,
um HP e uma meta. Criar duas entidades com turnos independentes seria outra mecânica.

### 14. Como funciona crítico e chance de acerto?

Não há sorteio depois do minijogo. Precisão zero é erro. Com pelo menos 95%,
a fórmula usa o multiplicador da arma. Os campos hit_chance/critical_chance
existem no modelo, mas não são usados pelo combate atual.

### 15. Quanto dano o cajado aplica?

Uma tentativa usa a média das três pontuações, incluindo erros, para calcular dano.
Acertar dois/três alvos distintos acrescenta 10%/20%. Não são três danos máximos
independentes nem projéteis que atravessam todos os alvos.

### 16. Por que min e max aparecem tanto?

São formas de impor limites locais. Exemplo: `max(0, hp - dano)` evita vida negativa.
`min(cura, hp_faltante)` evita ultrapassar o máximo. Denominadores protegidos evitam
divisão por zero em dados que poderiam ser zero. Não substituem toda validação:
a factory ainda exige um tipo conhecido e certos helpers pressupõem arena válida.

### 17. Por que guardar posições em Vector2?

Reúne x/y e operações como somar velocidade, medir distância, normalizar e rotacionar.
Uma posição em float pode acumular deslocamentos pequenos; converter para inteiro
fica principalmente na apresentação. Arredondar toda posição a cada frame perderia
frações do movimento.

### 18. Por que não mover uma quantidade fixa por frame?

Máquinas podem desenhar quantidades diferentes de frames. Velocidade × dt mantém
a intenção de pixels por segundo. Os subpassos melhoram a integração física.
Não significa que toda aproximação numérica é absolutamente idêntica em qualquer
sequência de passos.

### 19. Por que a diagonal não fica mais rápida?

O vetor (1, 1) tem comprimento maior que (1, 0). Normalizar faz a direção ter
comprimento um antes de multiplicar pela velocidade. Vetor zero é tratado à parte.

### 20. Como detecto uma espada diagonal?

Por distância do centro do coração ao ponto mais próximo do segmento, considerando
raios/espessura. A bounding box do F3 é uma representação visual envolvente,
não a regra completa de contato dessa espada.

### 21. Por que a vida não acaba em um único segundo de contato?

Depois de um contato aceito, há 0,9 s de invulnerabilidade. Testar colisão em vários
frames não significa descontar HP em todos eles.

### 22. Por que os ataques têm aviso?

O aviso torna a intenção visível antes do dano. Segment com active=False desenha
o indicador, mas não causa contato. Depois o padrão constrói o segmento ativo.

### 23. Como evito o mesmo ataque duas vezes?

DefenseRound exclui o nome do padrão anterior antes de sortear.
As instâncias ainda podem variar trajetórias e intervalos internamente.
Não é uma sequência fixa decorada.

### 24. Como o programa se adapta à janela?

Desenha em 640×480 e escala proporcionalmente. O mouse recebe transformação inversa.
Não recalcula um layout de página web nem oferece mais espaço textual em monitor maior.

### 25. Como funcionam as letras aparecendo?

TextBox acumula caracteres visíveis por segundo e desenha uma fatia do texto pronto.
A API não está enviando cada letra individualmente para a tela nessa implementação.

### 26. Os atributos são todos privados?

Não. Atributos como current_hp são públicos. O prefixo _ indica uso interno por
convenção; não é uma barreira de segurança. Property permite controlar/calcular
o acesso em alguns casos. AttackResult usa frozen para impedir reatribuição normal
dos seus campos.

### 27. Por que usar None em vez de uma lista vazia no argumento padrão?

Argumentos padrão são criados quando a função é definida. Uma lista padrão mutável
poderia ser compartilhada por várias instâncias. Backpack cria a lista dentro do
construtor quando recebe None.

### 28. Um teste com IA falsa não é inútil?

Ele testa regras e interface com condições conhecidas e reproduzíveis.
Uma resposta real varia e pode falhar por rede/cota, dificultando identificar
um erro do programa. Há scripts separados para verificar a integração real.
Os dois tipos respondem a perguntas diferentes.

### 29. Os testes garantem que não há erros?

Não. Cobrem casos escolhidos e contratos importantes. Não são prova completa,
não há porcentagem de cobertura medida, e revisão visual continua necessária.
O título provisório mostrou por que funcionamento e acabamento precisam ser
observados separadamente.

### 30. Como uma alteração chega ao professor?

Alterar o código muda a execução pelo fonte. O executável antigo continua contendo
a versão construída anteriormente. É preciso gerar, testar e enviar um pacote novo.
Por isso a correção do título exigiu reconstruir as três versões.

### 31. Um EXE funciona no Mac?

Não. Cada sistema precisa de seu pacote. O .app do Mac também contém dependências
e precisa da arquitetura adequada. Os pacotes atuais têm alvo macOS 15 ou mais novo;
não houve garantia de teste manual em toda versão anterior ou em toda máquina.

### 32. Como acrescentar um inimigo?

Além da classe/instância com personalidade e HP, é preciso ligar ENEMIES, sprite,
PATTERNS e música/reação se ele usar essas áreas. Novos padrões precisam ser
implementados e os rótulos de F3 atualizados. Interface básica pode ser reutilizada,
mas não basta criar um nome e esperar que toda arte/ataque apareça sozinho.

### 33. Como acrescentar uma arma?

Criar um preset Weapon com tipo, implementar uma subclasse PlayerAttack e registrá-la
na factory. Inserir a arma onde for oferecida e ampliar verificações/diagnóstico.
Se usar o mesmo contrato de resultado, o controlador e a maior parte da UI podem
continuar genéricos.

### 34. O que ainda não foi implementado?

Lobby explorável, loja, salvamento entre execuções, progressão real de nível/XP
e batalhas com várias entidades inimigas independentes. Existirem preço, raridade
ou o rótulo LV não significa que esses sistemas estejam prontos.

### 35. Que escolhas mantiveram o projeto simples?

Formas geométricas nas armas/projéteis; uma tela de batalha; modelos de item
reaproveitados; dois modos de movimento para Heart; classes de padrão pequenas;
configuração em arquivo e efeitos com reserva. Há limites: não é um editor de UI,
motor físico completo nem framework de cenas universal.

## Leitura de sintaxe que aparece repetidamente

- `self.x`: valor guardado naquela instância; `Classe.VOLUME`: valor comum da classe.
- `super()`: acesso à implementação da base.
- `is None` / `is item`: identidade, apropriada para sentinela e referência exata.
- `isinstance(item, Weapon)`: aceita instâncias desse tipo, inclusive subclasses.
- `x if condição else y`: expressão condicional que produz um valor.
- `and` e `or`: avaliação com curto-circuito; também podem devolver o próprio operando.
- `dict.get(chave, padrão)`: acesso opcional; `dict[chave]` exige que a chave exista.
- `enumerate(lista)`: índice e elemento; `zip(a, b)`: pares correspondentes.
- Compreensão de lista: constrói/filtra uma lista sem mudar o propósito da operação.
- `*scores` em parâmetro: reúne argumentos; `*iterável` em chamada/lista: expande valores.
- `tuple[float, ...]`: anotação de tupla de tamanho variável. Type hints não validam
  automaticamente toda entrada em tempo de execução.
- `str | None`: valor pode ser string ou None.
- `@dataclass(frozen=True)`: resultado com campos gerados e reatribuição bloqueada.
- `with`: controla abertura/fechamento de recurso ou duração de um patch.
- `try/except/finally`: trata erro e garante limpeza.
- `raise NotImplementedError`: contrato ainda não implementado naquela base.
- `lambda damage: True`: função curta usada como callback no diagnóstico.
- `surface.blit()`: copia pixels de uma Surface para outra, não desenha texto sozinho.
- `font.render()`: cria a Surface com o texto, que depois precisa ser copiada.
- `clip`: limita onde desenhar; não substitui teste de colisão da mecânica.
- `accuracy:.0%`: formata fração como percentual. Score da IA já é de 0 a 100;
  durabilidade e precisão são frações de 0 a 1.
- Comentário e docstring: explicam intenção; não substituem a execução das regras.
  Uma docstring pode ficar antiga, como a descrição inicial do pacote battle.

## Exercícios para verificar entendimento

1. Seguir Enter no ITEM até a quantidade da poção cair, identificando cada objeto envolvido.
2. Explicar o que precisa mudar para a barra de HP ficar maior sem mudar o HP.
3. Calcular dano da espada com precisão 0,5 e sem bônus, e depois com precisão 1.
4. Mostrar por que pressionar duas teclas diagonais não aumenta a velocidade.
5. Explicar como uma resposta de rede chega à caixa sem o worker desenhar.
6. Distinguir modelo Weapon, sessão SwordAttack e resultado AttackResult.
7. Explicar por que uma espada parada ainda existe mesmo que segments seja limpo.
8. Identificar um atributo existente que não representa uma funcionalidade completa.

Se consigo seguir esses percursos no código e justificar os limites, consigo sustentar
a explicação. Decorar nomes de 61 classes sem entender as chamadas entre elas não
substitui esse entendimento.
