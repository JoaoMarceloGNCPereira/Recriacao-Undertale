# 3. Estados da batalha e conversa com IA

## battle/state.py

**Papel:** definir BattleState, um Enum com as etapas possíveis do encontro.

PLAYER_MENU, PLAYER_ATTACK, ATTACK_RESULT, ENEMY_ATTACK, DEFEAT, ACT_INPUT,
ACT_WAITING, ACT_RESPONSE, ITEM_MENU, MERCY_MENU e VICTORY são opções distintas.

`auto()` gera valores para os membros. As regras usam o nome da opção; o número
interno não representa vida, ordem de turno ou posição de botão.

Uma máquina de estados significa que a mesma entrada tem interpretação diferente
conforme a etapa. Enter pode confirmar uma ação, enviar texto ou avançar uma página.
O enum sozinho não executa a troca: os métodos do controlador e da tela a coordenam.

## battle/controller.py — BattleController

**Papel:** guardar e decidir as regras de um encontro. Não desenha nem importa Pygame.

O construtor cria Enemy, Player, Backpack, BattleFlavor e ActConversation. A conversa
recebe **o mesmo objeto Enemy** usado pelo combate. Assim, ACT e FIGHT compartilham a vida.

### Seleção e ataque

`select_action()` só abre opções quando o estado é PLAYER_MENU. ACT escolhe entre
digitar, esperar ou reler; ITEM abre mochila; MERCY abre sua confirmação; FIGHT guarda
a arma válida daquela tentativa e entra em PLAYER_ATTACK.

`resolve_attack(result)` só aceita resultado em PLAYER_ATTACK. Calcula o dano,
reduz a vida, registra a reação e desgasta a arma em 5% da durabilidade máxima.
Mesmo um erro desgasta uma tentativa concluída. Quebrar limpa a arma equipada.
O estado muda para ATTACK_RESULT.

Esse estado também impede reaplicar o mesmo dano em cada frame: a tela pode continuar
consultando o mesmo resultado, mas o controlador recusa resolvê-lo novamente.

`finish_attack_result()` decide depois da leitura: inimigo morto vira vitória por
combate; misericórdia disponível devolve o menu sem contra-ataque imediato; caso
contrário, começa a defesa.

### Defesa e derrota

`start_defense()` limpa as marcações de turno pendente, entra em ENEMY_ATTACK e zera
o contador de contatos daquela defesa.

`receive_enemy_hit(damage)` reduz a vida por `max(1, damage - defense_bonus)`, sem
deixar HP negativo. Devolve se o jogador continua vivo. O mínimo de um impede que
uma poção de defesa torne todo contato inofensivo.

`finish_defense()` só devolve o menu se o encontro ainda estiver em ENEMY_ATTACK.
Se o dano já marcou DEFEAT, não transforma a derrota de volta em partida ativa.

### ACT

`send_act()` exige ACT_INPUT e uma requisição aceita pela conversa. Entra em ACT_WAITING.
`update()` consulta a fila sem bloquear e recolhe uma resposta pronta.

Ao receber resultado, atualiza texto, score e aceitação. Um erro não apaga uma
aceitação anterior nem substitui score por None. Respostas depois de vitória,
derrota ou inimigo morto são descartadas para a regra daquele encontro.

Se o jogador saiu enquanto aguardava, o resultado é guardado sem forçar a tela a
voltar ao ACT. Se estava em ACT_WAITING, a interface pode abrir ACT_RESPONSE.

`finish_act_reading()` cobra defesa somente quando há turno ainda pendente e sem
erro/rendição. `act_turn_spent` impede cobrar outra defesa só por reler uma resposta.

### Voltar e gastar turno

`return_to_menu()` respeita as fases obrigatórias. Não permite fugir de uma defesa
ativa ou do resultado ainda não resolvido. Se poção ou ACT já gastou turno, sair
encaminha para defesa. Equipamento sozinho não marca turno gasto.

### MERCY

`surrender_by_strength` verifica vida positiva e limite do perfil.
`mercy_available` combina aceitação pela IA ou rendição por força, exigindo inimigo
vivo e encontro não encerrado.

`spare_enemy()` exige MERCY_MENU e disponibilidade. Só essa confirmação declara
vitória pacífica. A IA dizer que aceitou a paz não encerra automaticamente a partida.

### Mochila

`use_inventory_item(index)` valida estado e índice, identifica Weapon ou Potion e
delega. Item comum só retorna aviso.

`_toggle_equipped_weapon()` usa a referência do modelo.
`_use_potion()` calcula a cura efetiva, valida que existe algum efeito, consome uma
unidade, soma bônus e marca item_turn_spent. `item_action_succeeded` orienta o feedback
visual; não é o próprio efeito da poção.

`dialogue_lines` é uma property que delega o texto a outro módulo.

## battle/dialogue.py

**Papel:** `build_dialogue_lines(controller)` transforma o estado em mensagens.
Retorna tuplas de strings e não aplica efeitos.

A ordem importa: derrota, defesa, menu, vitória e telas específicas precisam mostrar
a mensagem adequada. MERCY disponível tem prioridade sobre reações de raiva.
Knight usa plural na concordância.

Separar esse código evita misturar redação das mensagens com cálculo de dano e
transições. Não é um banco de respostas da IA: a resposta do ACT vem de act_text.

## battle/flavor_text.py

**Papel:** frases locais de reação ao combate. Não chama Gemini.

REACTIONS contém variantes por inimigo e por evento: hit, miss, hurt, flawless,
streak e damage_taken. BattleFlavor guarda as últimas frases de ataque e defesa.

- `_choose()`: sorteia evitando repetição imediata dentro da mesma categoria.
- `record_attack()`: dano zero é miss; dano positivo com HP restante até 40% é hurt;
  caso contrário é hit. Limpa a reação de defesa antiga.
- `record_defense()`: conta defesas perfeitas consecutivas. Um contato zera a sequência.
- `menu_lines()`: apresenta as frases já escolhidas. Desenhar 60 frames não sorteia
  60 mensagens nem altera a batalha.

O estado de raiva está representado nessas reações textuais. Não existe aqui um
atributo de raiva que aumente velocidade ou dano.

## ai/enemy_chat.py — EnemyChatClient

**Papel:** adaptar o jogo ao SDK do Gemini.

O construtor carrega `.env` com `override=False`: uma variável já existente no
ambiente não é substituída pelo arquivo. Obtém a chave e importa google.genai.
Importações tardias permitem dar erros compreensíveis quando o ACT é solicitado.

Cria o cliente com timeout de 30.000 ms e um chat com instruções de sistema:
nome, personalidade, português, resposta curta, contexto de HP e tag SCORE.
O modelo é selecionado por GEMINI_MODEL. `temperature=0.8` é um parâmetro de geração,
não “80% de inteligência” nem probabilidade de acerto de um ataque.

`send_message()` acrescenta HP e fala do jogador ao contexto e envia ao mesmo chat,
preservando o histórico da sessão. Se já estava convencido, devolve uma resposta
local sem nova chamada. Resposta vazia vira erro.

A expressão regular `r"\[SCORE:\s*(\d+)\]"` procura a tag numérica. O número é
convertido para inteiro e limitado entre 0 e 100. A tag sai do texto mostrado.

Sem tag válida, a implementação mantém o score anterior e mostra o texto recebido.
A regex não interpreta um número negativo como score válido. A aceitação torna-se
verdadeira quando o valor atinge a meta e permanece verdadeira nesse cliente.

**Limite importante:** SCORE é uma avaliação gerada pelo modelo. Não existe prova
local de que uma frase foi engraçada nem proteção completa contra o jogador tentar
convencer a IA a produzir a tag desejada. O código limita o número e aplica as regras,
mas o julgamento do diálogo continua sendo do modelo.

## battle/act_conversation.py — ActConversation

**Papel:** fazer a espera de rede acontecer fora do loop gráfico.

`send_message()` recusa texto vazio ou pedido duplicado enquanto busy. Inicia
uma Thread daemon com alvo `_request_enemy_response()` e retorna imediatamente.

O worker chama `enemy.try_to_convince()` com o HP capturado no envio. Monta um
dicionário com dialogue, score, convinced e error. Em caso de exceção, gera mensagem
de erro, oculta a chave quando ela aparece no detalhe e limita o tamanho do detalhe.
Coloca o resultado em Queue.

`get_completed_response()` usa `get_nowait()`: fila vazia devolve None imediatamente.
Quando recolhe um resultado, libera busy. A UI e as regras são atualizadas no loop
principal, não dentro da thread.

Thread não é outro programa nem uma solução automática para tarefas pesadas de CPU.
Aqui é adequada porque existe espera por rede. Daemon evita manter o processo aberto
só por uma requisição pendente depois que a janela fecha. Não cancela a requisição
sempre que o jogador pressiona Esc.

Cada encontro possui sua fila e sua conversa. Uma resposta de uma batalha abandonada
não é colocada na fila do encontro novo.

## Percurso completo de uma mensagem

```text
TEXTINPUT -> TextInput.text
Enter -> TextInput.handle_event() devolve string
BattleScreen -> BattleController.send_act()
ActConversation -> Thread -> Enemy.try_to_convince()
Enemy.chat_client -> EnemyChatClient -> Gemini
resposta + SCORE -> dicionário -> Queue
GameApp.update() -> BattleScreen.update() -> BattleController.update()
ACT_RESPONSE -> TextBox -> leitura -> defesa ou nova conversa/MERCY
```

TextInput não chama Gemini, TextBox não busca mensagens, e EnemyChatClient não muda
a tela. Essa divisão permite testar cada responsabilidade com respostas controladas.
