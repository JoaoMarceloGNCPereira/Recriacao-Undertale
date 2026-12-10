# 2. Personagens, mochila e itens

## models/entities.py

**Papel:** representar jogador e inimigos, com vida e características próprias.
Não guarda a posição do coração na arena; essa posição pertence a Heart.

### Player

Guarda `current_hp`, `max_hp`, `strength_bonus` e `defense_bonus`.
O controlador inicia o jogador com 20/20 HP. Os bônus começam em zero.

“Temporário” aqui significa que os bônus duram o encontro. Não existe um timer
que os retire no turno seguinte. Um novo BattleController cria outro Player.

### Enemy

Guarda nome, vida máxima e atual, personalidade, meta de convencimento e
`_chat_client`. A vida existe desde a criação, independentemente de IA.

`chat_client` é uma property: a sintaxe de acesso parece um atributo, mas executa
código. Só cria EnemyChatClient se `_chat_client is None`. Esse carregamento tardio
permite abrir batalhas e lutar sem iniciar a integração da API.

`try_to_convince()` delega o diálogo ao cliente. Recebe uma fotografia do HP quando
chamado pela thread; se não receber esses valores, usa a vida do próprio inimigo.

### Frog, Knight e Skeleton

As três classes herdam de Enemy. `super().__init__()` chama o construtor da base
para preencher os dados comuns, em vez de repetir todas as atribuições.

| Classe | Nome | HP | Meta da IA |
|---|---|---:|---:|
| Frog | Froggit | 100 | 30 |
| Knight | Twin Knights | 180 | 70 |
| Skeleton | Skeleton Mage | 120 | 85 |

As personalidades são instruções textuais enviadas ao modelo, não árvores de decisões.
Frog é assustado e receptivo; Knight representa dois irmãos justos que discordam
em detalhes bobos; Skeleton é um antigo soberano poderoso, difícil de convencer,
mas sensível a piadas.

Os gêmeos são **um objeto Knight**. Compartilham HP, meta e histórico. As duas vozes
são produzidas no texto da IA; não existem dois controladores de inimigo independentes.

O pedido para o esqueleto ganhar cerca de 20–30 pontos por piada está no prompt.
Não há uma função local que reconheça piadas e some esses pontos com garantia.

**Pergunta:** “Herança faz cada inimigo atacar automaticamente?”
**Resposta:** não. Herança reaproveita o modelo Enemy. Os padrões de defesa são
outras classes e são associados ao inimigo pelo registro PATTERNS.

## models/items.py

**Papel:** modelos da mochila e dos objetos, independentes do Pygame.
A UI apresenta esses dados; BattleController aplica os efeitos no jogador.

### Backpack

Guarda `items`, uma lista de objetos, e `equipped_weapon`, uma referência a um deles.

`items=None` evita usar uma lista mutável compartilhada como argumento padrão.
Sem lista recebida, cada mochila cria uma lista própria.

| Operação | Como funciona e motivo |
|---|---|
| add_item | Anexa o objeto à lista. Não copia nem junta automaticamente itens de nomes iguais. |
| remove_item | Remove o objeto; se era a arma equipada, limpa a referência. |
| consume_item | Valida presença e quantidade, retira uma unidade e remove a entrada ao chegar a zero. |
| equip_weapon | Exige Weapon presente, quantidade positiva e durabilidade positiva. Confirmar a mesma arma a desequipa. |
| attack_type | Property que fornece o tipo da arma válida ou sword como padrão. |

`is` verifica identidade: é exatamente a mesma instância. `==` verifica igualdade
conforme o tipo define. Isso importa para equipar e para destacar uma poção consumida.
Se a última poção sumir, o objeto seguinte na lista não deve receber seu flash.

**Composição:** Backpack contém referências a Item. Backpack não herda de Item,
porque uma mochila guarda itens, mas não é um item de combate neste modelo.

### Item

É a base com nome, preço, durabilidade máxima e atual, raridade, descrição e quantidade.
`durability_ratio` retorna uma fração limitada entre zero e um. Máximo não positivo
produz zero, evitando divisão por zero.

Quantidade e durabilidade são independentes. Quantidade responde “quantas unidades?”;
durabilidade responde “quanto resta de uso?”. Uma arma equipada continua na mochila.

### Potion

Herda os campos de Item e acrescenta cura, força e defesa. Não modifica Player sozinha:
ela fornece valores para `BattleController._use_potion()`.

Cura é limitada ao HP que falta. Uma poção de cura sem efeito, com HP cheio, não é gasta.
Bônus positivos de força e defesa se acumulam no encontro; poção especial pode somar
os três efeitos.

### Weapon

Herda de Item e acrescenta dano mínimo/máximo, chances originais, multiplicador
e `weapon_type`. O tipo é um texto como sword ou staff que escolhe o minijogo.

Não há classes Sword, Bow, Axe e Staff de modelo neste código atual. São quatro
presets de Weapon. As classes SwordAttack, BowAttack, AxeAttack e StaffAttack são
as sessões interativas dos minijogos, outra responsabilidade.

`hit_chance` e `critical_chance` permanecem como dados e aparecem no inspetor.
**O combate atual não sorteia acerto nem crítico usando esses campos.**
A precisão decide o acerto; precisão de pelo menos 0,95 ativa damage_multiplier.

Preço e raridade também são dados disponíveis: não há loja, compra ou sorteio
de loot implementados só porque esses atributos existem.

### ItemFactory

Centraliza a criação dos presets. É um objeto com métodos de criação; não é uma
linguagem especial nem uma classe-base abstrata obrigatória.

- `create_item()`: cria Item comum.
- `create_potion()`: healing cura 10; strength dá 10 de força; defense dá 10 de defesa;
  special usa os pontos recebidos; tipo desconhecido cria Potion of Nothing com cura 1.
  Nos presets normais, os argumentos opcionais de pontos não substituem o efeito fixo.
- `create_sword()`: Weapon com tipo padrão sword e multiplicador 2.
- `create_bow()`: tipo bow e multiplicador 3.
- `create_magic_staff()`: tipo staff e multiplicador 1,5.
- `create_axe()`: tipo axe e multiplicador 2.

As fábricas de arma usam durabilidade máxima 1 e recebem a atual como fração.
Por exemplo, 0,85 representa 85%, e não 85 usos.

## battle/enemies.py

**Papel:** dicionário ENEMIES que associa uma chave interna a rótulo, classe criadora
e limite de rendição por força.

`"factory": Frog` guarda a própria classe, sem instanciá-la naquele momento.
`profile["factory"]()` chama essa classe e cria um inimigo novo.

Frog permite rendição com até 25% do HP; Knight, 20%; Skeleton usa zero e não
se rende por pouca vida. A IA ainda pode convencê-lo pela meta de 85.

Esse registro é compartilhado pela escolha de inimigos e pelas regras. Acrescentar
um inimigo completo exige também sprite, personalidade e associação de padrões;
não basta acrescentar uma linha neste dicionário.

## battle/setup.py

**Papel:** construir a mochila inicial de um encontro, usando ItemFactory.

`create_starting_backpack()` cria três poções de cura, duas de força, duas de defesa,
uma espada, um arco, um cajado, um machado e uma pedra com quantidade quatro.
São oito entradas de lista; quantidade não é o mesmo que número de entradas.

As armas começam com estes valores:

| Arma | Durabilidade atual | Dano mínimo–máximo |
|---|---:|---:|
| Training Sword | 0,85 | 6–12 |
| Wooden Bow | 0,60 | 5–10 |
| Old Staff | 0,40 | 4–14 |
| Training Axe | 0,80 | 5–16 |

Nenhuma arma é equipada automaticamente. A espada padrão funciona mesmo sem
equipamento válido. A pedra permite testar itens que podem ser vistos e inspecionados,
mas não têm ação de batalha.

**Por que função separada:** o controlador não precisa misturar inicialização das
regras com uma longa lista de parâmetros de itens.

## Percurso de uma poção

```text
InventoryView retorna índice
 -> BattleScreen guarda referência do objeto
 -> BattleController.use_inventory_item()
 -> _use_potion() calcula cura e bônus
 -> Backpack.consume_item() reduz quantidade
 -> Player recebe efeitos
 -> InventoryView recebe aviso/flash
 -> SoundEffects toca sucesso
```

O dano inimigo depois da poção não começa dentro de Potion. O controlador marca
`item_turn_spent`; sair da mochila encaminha para a defesa. Equipar uma arma não
marca esse gasto. Enquanto a mochila continua aberta, a implementação permite
usar mais de uma poção antes de sair.
