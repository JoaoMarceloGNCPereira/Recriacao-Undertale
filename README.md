# Recriação de Undertale

Protótipo de um jogo inspirado em Undertale, feito com Python e Pygame.

**F3** liga/desliga o inspetor visual de leitura: passe o mouse para ver os limites dos componentes e seus atributos. Veja [como usar na apresentação](#inspetor-visual-para-a-apresentação).

Para estudar o código e preparar a apresentação, leia o [guia de apresentação e próximas etapas](docs/presentation_guide.md). Ele reúne o que já foi feito, explicações, roteiro de demonstração, perguntas prováveis e o plano de continuidade.

## Rodar no Windows

1. Instale [Python](https://www.python.org/downloads/) **3.12, 3.13 ou 3.14**. Na instalação, marque `Add Python to PATH`.
2. Baixe ou clone este repositório.
3. Dê duplo clique em `run.bat`.

Na primeira execução, o script cria a pasta `.venv`, instala as bibliotecas e abre o jogo. Nas próximas, ele apenas confirma as dependências e inicia o jogo.

Também é possível executar pelo PowerShell:

```powershell
.\run.ps1
```

## Instalação manual

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Main.py
```

## Chave da IA (opcional)

A janela principal permite conversar com Froggit no ACT, receber respostas reais, poupar pelo MERCY e acessar a mochila pelo ITEM. FIGHT ainda é uma prévia: os minijogos de ataque e a defesa entrarão depois. O script `test_act.py` continua disponível para testar a conversa pelo terminal.

O protótipo principal abre sem IA. Para usar inimigos com conversa por Gemini, copie `.env.example` para `.env` e coloque sua chave:

```text
GEMINI_API_KEY=sua_chave_aqui
```

O arquivo `.env` é ignorado pelo Git e nunca deve ser enviado ao repositório.

## Compatibilidade

O projeto usa `pygame-ce`, uma versão mantida e compatível da API Pygame. Ele é testado automaticamente no GitHub Actions com Python 3.12, 3.13 e 3.14 em cada envio ao repositório.

## Teste rápido

### Conversa ACT com IA

Dê dois cliques em `test_act.bat`. Ele instala as dependências na `.venv` e inicia a conversa no Python do projeto. Use `/sair` para encerrar.

Para testar uma única mensagem pelo PowerShell:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run.ps1 -EntryPoint test_act.py -Message "Podemos conversar em paz?"
```

Se as dependências já estiverem instaladas:

```powershell
.\.venv\Scripts\python.exe test_act.py
```

Se aparecer `No module named 'dotenv'`, o interpretador usado está sem `python-dotenv`. Instalar uma biblioteca na `.venv` não a instala no Python global. Na IDE, selecione `.venv\Scripts\python.exe` como interpretador do projeto; ou use `test_act.bat`.

O modelo padrão é `gemini-3.5-flash-lite`. A variável opcional `GEMINI_MODEL` no `.env` permite trocar o modelo sem editar o código, caso o provedor retire uma versão. A conversa requer internet e uma chave com acesso ao modelo.

### Inicialização gráfica

Para conferir a inicialização sem abrir uma janela do jogo:

```powershell
.\.venv\Scripts\python.exe tests\smoke_test.py
```

## Preparação para um executável futuro

`AppPaths.py` separa arquivos internos (como a fonte `determination.ttf`) de configuração editável (`.env`). Os caminhos são absolutos e não dependem da pasta de onde você abre o programa.

Com PyInstaller, os recursos internos serão localizados por `__file__`. A configuração externa será procurada ao lado de `sys.executable`, o `.exe`. A chave continua fora do programa: cada instalação fornece seu `.env` ou uma variável de ambiente, que tem prioridade. Nunca inclua a chave pessoal no pacote distribuído.

Quando chegar a hora de empacotar, será necessário instalar PyInstaller no ambiente de build e incluir a fonte com `--add-data "determination.ttf:."`. O teste ACT usa `input()`, por isso deve ser empacotado com console. Já o jogo poderá dispensar o console quando toda a interação estiver na interface gráfica.

Esta etapa prepara os caminhos e as dependências; ainda não gera nem valida um `.exe`. O executável final deverá ser construído e testado no sistema de destino, incluindo uma chamada real à IA.

Referências: [caminhos no PyInstaller](https://pyinstaller.org/en/stable/runtime-information.html), [opções de empacotamento](https://pyinstaller.org/en/stable/usage.html) e [python-dotenv](https://pypi.org/project/python-dotenv/).

## Interface: primeira etapa

### Rodar e controlar

Abra `run.bat`, ou execute `Main.py` pelo Python da `.venv`. A janela começa em 960×720, limitada ao tamanho do monitor quando necessário. É possível arrastar suas bordas para redimensionar.

```powershell
.\.venv\Scripts\python.exe Main.py --width 1280 --height 720
```

- Setas esquerda/direita ou A/D: selecionar uma ação.
- Enter ou espaço: abrir sua prévia.
- Mouse: passar sobre um botão seleciona; clique esquerdo confirma.
- Esc ou botão direito do mouse: voltar da prévia para o menu.
- X da janela: encerrar.

O painel central, o status e a região do inimigo já estão posicionados. O retângulo escrito `SPRITE` é um marcador temporário, a ser substituído pela imagem do inimigo. A bola de teste foi removida do loop atual.

### Como o layout funciona

Desenhamos em uma superfície lógica de **640×480**, como uma prancheta de tamanho fixo. `Viewport` amplia ou reduz essa superfície para caber na janela mantendo a proporção. Quando a janela tem outra proporção, sobram faixas pretas. Isso evita esticar personagens e desorganizar os elementos.

É adaptação por escala, e não reorganização de conteúdo como media queries na web. Janelas pequenas reduzem também as letras; para apresentar, prefira pelo menos 640×480. A ampliação usa nearest-neighbor para preservar as bordas de pixel art. Escalas inteiras (por exemplo 1280×960) produzem pixels mais uniformes.

O `Panel` define um retângulo e sua área de conteúdo, descontando borda e padding. O painel do menu não tem borda visível. Sua função é distribuir quatro retângulos com a mesma largura e intervalos iguais. Cada botão tem seu próprio painel para desenhar a borda. Assim, alterar a região do menu exige recalcular os filhos em um único lugar.

O desenho e o clique usam o **mesmo retângulo** do botão. Como o mouse chega em coordenadas da janela, `Viewport.to_logical()` primeiro desconta as faixas pretas e depois desfaz a escala. Um clique nas faixas retorna `None` e é ignorado.

### Responsabilidades dos arquivos

| Arquivo | Responsabilidade |
|---|---|
| `Main.py` | Ler argumentos, inicializar Pygame e abrir o jogo. |
| `game.py` | Manter o loop de eventos e desenho a 60 FPS. |
| `ui/viewport.py` | Escala, faixas pretas e coordenadas do mouse. |
| `ui/layout.py` | Posições e tamanhos lógicos da batalha. |
| `ui/panel.py` | Retângulo, área interna, borda e distribuição em linha. |
| `ui/theme.py` | Cores e cache de fontes. |
| `ui/button.py` | Aparência do botão, teste de posição e coração de seleção. |
| `ui/menu.py` | Navegação e confirmação de ações por eventos. |
| `ui/battle_screen.py` | Composição visual e encaminhamento da entrada. |
| `ui/text_box.py` | Quebra de linhas, páginas, digitação progressiva e indicadores de leitura. |
| `ui/text_input.py` | Barra de texto, Backspace, Enter e cursor piscante. |
| `ui/inventory_view.py` | Lista de itens, seleção e páginas da mochila. |
| `battle/controller.py` | Estados do menu e ACT, respostas e convencimento. |
| `battle/act_chat.py` | Requisição à IA em uma thread e entrega da resposta por uma fila. |
| `battle/setup.py` | Criar a mochila inicial usando os métodos de `ItemsCreator`. |
| `Items.py` | Classes originais de itens, poções, armas e mochila, com quantidade e equipamento. |

`Buttons.py` e `Renderer.py` são os protótipos antigos e foram marcados como legados para comparação; o novo `Main.py` não os importa. `BattleSystem.py` também continua como protótipo antigo. O ACT gráfico reutiliza `Entities.Frog` e `AI_Chat.EnemyAIChat` através de `battle/act_chat.py`.

### Eventos e estado, como na calculadora

O padrão continua sendo `for event in pygame.event.get()`: receber os eventos disponíveis e seguir desenhando, sem usar `input()` dentro do loop gráfico. `ActionMenu.handle_event()` recebe `KEYDOWN`, `MOUSEMOTION` e `MOUSEBUTTONDOWN` e devolve uma ação quando ela é confirmada. Segurar o mouse não repete cliques a cada frame.

O controlador passa de `PLAYER_MENU` para `ACTION_PREVIEW`. A prévia mostra um texto e recebe Esc ou botão direito para voltar; ela não executa a mecânica futura. Só o menu ativo recebe navegação entre ações. Na prévia, as setas navegam pelo texto. Esse controle de foco será importante no ACT, para a digitação não ativar outras partes da tela.

Na terceira etapa, a entrada de texto foi implementada nesse mesmo modelo: `KEYDOWN` cuida de Enter e Backspace; `TEXTINPUT` recebe o texto digitado, incluindo acentos. O envio à IA fica em background, enquanto o loop continua desenhando.

### Verificações desta etapa

```powershell
.\.venv\Scripts\python.exe tests\smoke_test.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
```

Os testes verificam alinhamento, separação entre regiões, conversão do mouse em cinco tamanhos de janela, cliques nas faixas externas, navegação circular, confirmação/retorno e desenho após redimensionamento. Eles rodam sem chave de IA e sem abrir uma janela visível.

## Texto: segunda etapa

Na segunda etapa, o ACT usava uma fala local longa para testar a leitura. Na terceira etapa descrita abaixo, esse exemplo foi substituído pela conversa real. O componente de leitura continua sendo o mesmo.

### Por que usamos páginas

Mantemos uma fonte de tamanho fixo (20 pixels lógicos) e dividimos o texto em páginas. Isso combina com o painel de batalha e mantém a leitura previsível. Uma scrollbar exigiria controlar rolagem e arraste; reduzir a fonte em função do tamanho da resposta poderia tornar falas longas ilegíveis.

Cada página mostra até três linhas no layout atual. O rodapé fica reservado para as instruções, o número da página e as setas. O tamanho da janela continua sendo tratado por `Viewport`: redimensionar amplia ou reduz a composição inteira, sem recalcular a fonte em função da quantidade de texto.

### Controles durante a leitura

- Enter, espaço ou seta direita: completar a página se ela ainda estiver sendo escrita; depois, avançar. Na última página completa, voltar ao menu.
- Clique esquerdo dentro do painel: o mesmo comportamento de completar/avançar.
- Seta esquerda ou clique na seta amarela à esquerda: reler a página anterior, já completa.
- Esc ou botão direito dentro da área do jogo: voltar ao menu imediatamente.

A seta amarela à direita aparece quando a página está completa e existe uma próxima. Na última página, o rodapé informa como retornar. As faixas pretas externas continuam ignorando cliques.

### Como foi implementado

Toda a leitura fica em uma única classe, `TextBox`, sem novas bibliotecas:

1. `set_text()` recebe o texto e começa na primeira página.
2. `_wrap_lines()` usa `font.size()` para medir a largura das palavras. Ao ultrapassar a área interna, começa uma linha. Uma palavra maior que o painel é dividida em caracteres. Quebras de linha explícitas são preservadas.
3. As linhas são agrupadas em uma lista de páginas conforme a altura disponível, descontando o rodapé.
4. `update(dt)` soma `characters_per_second * dt` ao contador de caracteres visíveis, limitado ao tamanho da página. O padrão é 90 caracteres por segundo.
5. `draw()` desenha somente a parte já revelada do texto. `advance()` revela o restante ou troca de página, conforme o contador.

`dt` é o tempo em segundos desde o frame anterior: `clock.tick(60) / 1000`. O loop chama `update(dt)` e depois desenha. Não há `sleep()`, `input()` nem um segundo loop esperando a digitação terminar. Por isso a janela continua recebendo eventos enquanto as letras aparecem. Para mudar a velocidade, altere `characters_per_second` no construtor de `TextBox`.

Na terceira etapa, as respostas da IA passaram a ser entregues ao mesmo `set_text()`, reaproveitando a paginação e a animação.

Os testes também verificam palavras muito longas, acentos, quebras explícitas, texto vazio, preservação do conteúdo nas páginas, velocidade por tempo, avanço/retorno e botão direito. O teste gráfico agora atualiza a animação antes de desenhar a prévia.

## ACT com IA: terceira etapa

Abra `run.bat`, selecione ACT e digite na barra inferior do painel. Enter envia. A barra fica desativada durante a espera e durante a leitura. Enter ou clique no texto completa a página e avança; no fim da resposta, Enter libera a barra para outra mensagem. Esc ou botão direito volta ao menu, preservando o rascunho.

O campo tem limite de 300 caracteres, aceita espaços e acentos e apaga com Backspace (inclusive mantendo a tecla pressionada). A edição é simples, sempre no final do texto. Mensagens vazias não são enviadas. Quando a mensagem fica maior que a barra, ela mostra o trecho final sem apagar o restante.

O painel ACT é um pouco mais alto para reservar espaço à barra sem sobrepor resposta, rodapé ou status de vida. O indicador de convencimento mostra o valor devolvido pela IA. Na quarta etapa, o convencimento passou a liberar MERCY; a batalha só termina quando o jogador confirma que quer poupar.

### Entrada parecida com a calculadora

`TextInput` guarda uma string chamada `text`. O fluxo é:

1. `TEXTINPUT`: acrescentar `event.text` à string. Diferente de usar também `KEYDOWN.unicode`, isso evita inserir o mesmo caractere duas vezes e trata texto com acentos pelo mecanismo do Pygame.
2. `KEYDOWN` de Backspace: usar `text[:-1]`.
3. `KEYDOWN` de Enter: devolver o texto para o controlador enviar.

Espaço, A e D continuam sendo texto quando a barra está ativa. Eles não acionam o menu. `start_text_input()` e `stop_text_input()` acompanham o estado da tela.

### Como a espera não trava a janela

Há apenas uma classe para a comunicação assíncrona, `ActChat`, usando `Thread` e `Queue` da biblioteca padrão:

- `send()` marca a conversa como ocupada e inicia uma thread para a requisição. Isso impede dois envios simultâneos.
- Na primeira mensagem, a thread cria um `Frog`, que usa o cliente Gemini existente. O mesmo inimigo/cliente é reaproveitado nas próximas mensagens, mantendo o histórico.
- A thread coloca um resultado na fila: diálogo, score, convencimento ou erro. Ela não desenha nem altera componentes do Pygame.
- A cada frame, `poll()` verifica a fila sem esperar. Quando há resposta, o controlador muda o estado e a tela entrega o diálogo ao `TextBox`.

Os estados são `ACT_INPUT` (digitar), `ACT_WAITING` (aguardar) e `ACT_RESPONSE` (ler). Ao terminar a leitura, voltamos a `ACT_INPUT`. Os outros menus mantêm seus estados anteriores.

Sair do ACT enquanto a chamada está pendente não cancela a requisição: ela termina em background. A resposta fica guardada para a próxima entrada no ACT e não força o jogador a sair de outro menu. Falhas de rede, chave e respostas vazias viram mensagens legíveis; depois da leitura, o campo conserva a mensagem para permitir nova tentativa. Após mudar uma chave já carregada no `.env`, reinicie o jogo.

O jogo abre sem chave e só cria o cliente no primeiro envio. O timeout de cada chamada à API está configurado em 30 segundos. Cada instalação continua fornecendo sua própria chave externa ao futuro executável.

### Espaçamento entre palavras

`WORD_SPACING = 3`, em `ui/theme.py`, acrescenta três pixels lógicos a cada espaço no diálogo e na entrada. `measure_text()` calcula a largura com esse acréscimo; `draw_spaced_text()` usa o mesmo valor para desenhar. Assim a linha não parece caber no cálculo e estoura no desenho. Para deixar o texto mais ou menos espaçado, basta alterar essa constante.

### Como testar

A suíte automática usa um inimigo falso para validar o fluxo sem rede nem chave, incluindo espera, envios duplicados, resposta longa, reentrada, erros e nova tentativa. Não há respostas simuladas escondidas na execução normal: a janela usa Gemini de verdade.

O teste manual abaixo envia **uma mensagem real** pelo mesmo fluxo de eventos da interface, desenha enquanto aguarda e salva a primeira página. Requer rede, dependências e chave, e usa a cota da API. Não é executado no CI:

```powershell
.\.venv\Scripts\python.exe -X utf8 tests\check_live_act.py --screenshot interface_preview_act.png
```

## MERCY e mochila: quarta etapa

### Poupar o inimigo

Quando a resposta do ACT indica `convinced=True`, `mercy_available` passa a ser verdadeiro. O botão MERCY fica **verde-água**, inclusive fora da seleção. O coração vermelho continua mostrando qual botão está selecionado. A cor está em `MERCY_READY`, em `ui/theme.py`.

Escolher MERCY abre uma confirmação. Enter, espaço ou clique no texto confirma e leva ao estado `VICTORY`. Antes de o inimigo aceitar parar, o painel explica que é necessário conversar; confirmar não encerra a luta. Um erro de rede posterior não retira uma aceitação que já foi conquistada.

A vitória encerra aquele encontro: o jogador não pode consumir itens ou reabrir a batalha encerrada. Esc ou botão direito leva à seleção para iniciar outra batalha. Uma resposta de IA antiga não afeta um encontro novo. Recompensas e a rendição por pouca vida ainda não fazem parte desta etapa.

### Sua estrutura de itens foi mantida

Continuamos usando `Item`, `Potion`, `Weapon`, `Backpack` e `ItemsCreator` de `Items.py`. Os nomes e os argumentos antigos continuam funcionando. Espadas, arcos e cajados continuam sendo objetos `Weapon` criados por seus métodos existentes; não criamos outro modelo de inventário.

| Acréscimo | Motivo |
|---|---|
| `Item.quantity`, padrão 1 | Representar várias unidades iguais em uma entrada da lista. |
| `Item.durability_ratio` | Calcular a porcentagem de durabilidade, inclusive se o total for zero. |
| `Weapon.weapon_type`, padrão `sword` | Distinguir `sword`, `bow` e `staff` sem depender do nome do item. |
| `Backpack.equipped_weapon`, padrão `None` | Apontar para o próprio objeto da arma equipada, mantendo-a na lista. |
| `Backpack.consume_item()` | Tirar uma unidade e remover a entrada quando a quantidade chegar a zero. |
| `Backpack.equip_weapon()` | Equipar, trocar ou desequipar uma arma válida. |
| `Backpack.attack_type` | Indicar o tipo de ataque; sem arma válida, retornar `sword`. |
| `Player.strength_bonus` e `defense_bonus` | Guardar os efeitos das suas poções de força e defesa. |

`removeItem()` agora também limpa a referência se a arma removida estava equipada. A vida da interface vem do seu objeto `Player`, usando `currentHp` e `maxHp`, em vez de manter outra cópia da vida no controlador.

Quantidade e durabilidade são coisas diferentes: usar uma poção consome uma unidade da pilha. Equipar uma arma não gasta unidades nem durabilidade. O desgaste por atacar será tratado quando o FIGHT existir. Não há agrupamento automático por nome; duas armas podem ter o mesmo nome e durabilidades diferentes, por isso permanecem entradas separadas.

### Como usar a mochila

Escolha ITEM. Cima/baixo ou W/S selecionam um item; esquerda/direita ou A/D mudam de página. Também é possível clicar nas setas e nos itens. Cada página tem três entradas, com quantidade e durabilidade. `EQ` marca a arma equipada.

- **Poção:** Enter, espaço ou clique usa uma unidade. A cura respeita `maxHp`; força e defesa são somadas aos bônus do jogador. Se não houver nenhum efeito possível (por exemplo, poção apenas de cura com vida cheia), ela é guardada.
- **Arma:** confirmar equipa ou troca a arma. Confirmar a arma já equipada a desequipa. Armas com durabilidade zero não podem ser equipadas.
- **Item comum:** mostra quantidade, durabilidade e uma descrição curta; confirmar apenas informa que ele não tem uso em batalha.
- **Esc ou botão direito:** volta ao menu.

Os efeitos são aplicados por `BattleController.use_inventory_item()`. `InventoryView` só apresenta a lista e devolve o índice confirmado, seguindo o mesmo padrão de eventos que já usamos nos menus.

`battle/setup.py` monta uma mochila de demonstração com seus criadores: três tipos de poção, espada, arco, cajado e pedra. O conteúdo fica em memória e é recriado ao abrir o jogo. A vida começa cheia, então a poção de cura será preservada até haver dano. É possível experimentar força, defesa e troca de arma imediatamente.

Por enquanto, FIGHT mostra o tipo de ataque selecionado. `sword` é a base para a futura animação padrão, inclusive sem arma equipada; os minijogos e os efeitos dos bônus no combate ainda serão implementados.

Os testes cobrem os construtores antigos, efeitos e consumo de poções, remoção da última unidade, mochila vazia, equipamento, arma quebrada, páginas e cliques redimensionados, além do fluxo ACT → MERCY → vitória e respostas atrasadas da IA.

## Inspetor visual para a apresentação

Pressione **F3**, passe o mouse pelos elementos e pressione F3 novamente para voltar ao jogo. A tecla foi escolhida para deixar caracteres como a crase disponíveis no ACT. O botão X da janela continua funcionando no modo de inspeção.

O arquivo `debug_inspector.py` contém uma classe simples, `DebugInspector`. Ela reúne uma lista de regiões: nome, `pygame.Rect` e um dicionário de informações. Lê os retângulos dos componentes atuais, sem modificar os objetos inspecionados.

- Bordas **azuis**: regiões sob o mouse, incluindo seus painéis externos.
- Borda **amarela**: a menor região sob o mouse, cujos atributos aparecem na caixa.
- Entre os botões: aparece o painel do menu que normalmente não tem borda visível.
- No diálogo: aparecem fonte, página, linhas por página, velocidade e texto.
- Na barra ACT: aparecem texto, limite de caracteres e estado da entrada.
- Nos itens: aparecem os atributos de seus objetos `Item`, `Potion` ou `Weapon`, como quantidade, durabilidade e efeitos.
- No status e no inimigo: aparecem os dados correspondentes à região.

Cada atributo ocupa uma linha. Valores muito longos são abreviados com reticências apenas na visualização. Os números dos retângulos são coordenadas lógicas de 640×480; os cliques e o hover continuam funcionando após redimensionar.

O desenho testa posições acima, abaixo e ao lado do elemento para manter o tooltip dentro da tela e cobrir o mínimo possível do objeto. Um painel que ocupa quase toda a tela pode não deixar espaço completamente livre.

Enquanto o inspetor está ativo, os eventos não chegam aos comandos do jogo: passar o mouse não muda seleção, clicar não consome itens e Enter não envia mensagens. As atualizações normais, como digitação progressiva e chegada de uma resposta pendente da IA, continuam acontecendo. Isso é observação dos dados atuais, sem controles para editá-los.

Para mostrar ao professor: abra ITEM, ligue F3 e passe sobre uma poção. A classe e os campos são os mesmos de `Items.py`. Depois, saia do inspetor, volte ao menu e ligue novamente sobre o espaço entre os botões para demonstrar o container invisível.

Como funciona, em três passos:

1. `collect()` monta a lista dos elementos visíveis nesta tela/página.
2. `find_at()` usa `rect.collidepoint()` e ordena os resultados pela área. A menor caixa é a mais específica.
3. `draw()` desenha os contornos e o retângulo com as informações por cima da tela pronta.

`game.py` trata F3 e bloqueia as ações durante a inspeção. `BattleScreen.set_input_focus()` desativa a entrada nativa de texto no modo dev e a restaura ao sair, preservando o rascunho. O inspetor não percorre o cliente Gemini nem configurações de API; seus dados vêm dos componentes e dos itens listados explicitamente.

## Feedback visual e sons

Confirmar um botão do menu muda sua borda e texto para azul-claro por 0,18 segundo. Usar uma poção ou equipar/desequipar uma arma também dá um flash na linha: verde para sucesso, vermelho para ação indisponível. A mensagem de resultado continua no rodapé. Se a última unidade de uma poção acaba, ela some; o próximo item não herda seu flash.

O efeito usa um contador `flash_time`, reduzido por `dt`. Enquanto ele é maior que zero, o desenho usa a cor temporária. Em zero, volta à cor normal, respeitando a seleção e o verde de MERCY. Não há espera com `sleep()`, e segurar Enter não consome várias poções automaticamente.

O Pygame já fornece `pygame.mixer`. `sound_effects.py` usa dois efeitos 8-bit locais para confirmação e sucesso, e um bip gerado para ação indisponível. Eles são tocados ao confirmar menus, usar itens e confirmar MERCY. Passar o mouse e inspecionar com F3 não dispara sons.

Não adicionamos dependências. Os efeitos locais estão em `assets/audio/`, com origem e licença em `CREDITS.md`. Se faltarem ou estiverem inválidos, os bipes gerados continuam disponíveis como reserva: `math.sin()` gera uma onda simples, e `array('h')` guarda suas amostras de 16 bits. Ambos são módulos da biblioteca padrão do Python. Os sons são preparados ao abrir a tela e reaproveitados.

`Main.py` configura o mixer com `pre_init()` antes de `pygame.init()`. `SoundEffects` também respeita a frequência e o número de canais do mixer já inicializado. `sound.play()` inicia a reprodução em background e retorna imediatamente. Se o dispositivo não estiver disponível ou o formato não for suportado pelo gerador, os efeitos são omitidos e o feedback visual continua funcionando.

O volume dos efeitos está em `SoundEffects.VOLUME`, inicialmente `0.45`. Para silenciar os efeitos, use `0.0`. Os testes de áudio usam `SDL_AUDIODRIVER=dummy`, verificando os buffers, duração e tratamento de falhas, sem depender dos alto-falantes do computador. Ouça pelo `run.bat` para avaliar volume e timbre no seu equipamento.

Referência consultada: [documentação oficial do mixer do pygame-ce](https://pyga.me/docs/ref/mixer.html).

## Música de fundo e clique 8-bit

`music_player.py` usa `pygame.mixer.music` para tocar as faixas locais de `soundtrack/` em loop. A música é transmitida do arquivo em streaming, e os efeitos curtos usam `Sound`, por isso os cliques não interrompem a faixa.

| Contexto | Faixa fornecida |
|---|---|
| Início, configurações e seleção | 01 — Once Upon a Time |
| Froggit | 06 — Uwa!! So Temperate♫ |
| Cavaleiro | 59 — Spider Dance |
| Esqueleto | 46 — Spear of Justice |

O mapeamento segue a escolha deste projeto, não os encontros dessas músicas no jogo original. Ao abrir uma batalha, seu tema fica em loop em todos os menus, inclusive o menu de ações e a vitória. Alternar entre ACT, FIGHT, ITEM e MERCY não troca nem reinicia a música. A faixa 01 retorna apenas ao sair do encontro para os menus iniciais.

O campo `BattleController.enemy_theme` identifica o tema (`frog`, `knight` ou `skeleton`). `GameApp._sync_music()` escolhe pela cena: batalha usa o tema do inimigo; as outras cenas usam o menu. `MusicPlayer` guarda `current_theme`: se a faixa já é a correta, não recarrega nem reinicia. A troca tem uma entrada suave de 250 ms, sem `fadeout()` bloqueante. F3 não troca de faixa.

`MusicPlayer.VOLUME = 0.25` deixa o fundo abaixo dos efeitos (`SoundEffects.VOLUME = 0.45`). São controles separados; ajuste-os conforme o equipamento. A saída principal foi configurada para 44.100 Hz, 16 bits, estéreo.

A busca usa o número no nome do MP3, preservando os arquivos originais, inclusive caracteres especiais. Faixa ausente, arquivo inválido ou falta de áudio não impede o jogo de continuar. Uma falha não provoca nova tentativa de carregar o mesmo arquivo a cada frame.

O clique novo é [8bit Menu Highlight](https://opengameart.org/content/8bit-menu-highlight), de Fupi; o sucesso é [8bit Menu Select](https://opengameart.org/content/8bit-menu-select), do mesmo autor. Ambos foram publicados como CC0 e estão creditados em [assets/audio/CREDITS.md](assets/audio/CREDITS.md). As faixas de UNDERTALE foram fornecidas pelo responsável pelo projeto; a licença dos efeitos não se aplica às músicas.

Para o executável futuro, além da fonte, inclua `--add-data "assets:assets"` e `--add-data "soundtrack:soundtrack"` no empacotamento. A configuração externa continua separada. O build ainda precisará ser validado em outra máquina.

Referência: [documentação oficial de pygame.mixer.music](https://pyga.me/docs/ref/music.html). Os testes verificam o carregamento real dos quatro MP3s em áudio virtual, a coexistência com os efeitos, as trocas de contexto, a preservação da mesma faixa e arquivos ausentes/inválidos.

## Início, configurações e escolha de inimigo

O jogo agora abre no menu inicial. `GAME_TITLE`, em `ui/start_screen.py`, contém o título provisório. **Jogar** abre a tela centralizada de escolha entre sapo, cavaleiro e esqueleto. **Configurações** abre somente os ajustes essenciais.

- Cima/baixo ou W/S selecionam opções; Enter, espaço ou clique confirmam.
- Nas configurações, esquerda/direita ou os botões `-` e `+` ajustam o valor. Confirmar a linha também aumenta o valor ou passa ao próximo tamanho.
- Os dois volumes variam de 0 a 100%, em passos de 5%. A alteração é imediata e acompanha as próximas batalhas.
- Os tamanhos disponíveis vêm de `WINDOW_SIZES`, filtrados pelo tamanho do monitor. A janela também continua redimensionável pelas bordas; `--width` e `--height` ainda definem o tamanho inicial.
- As opções ficam apenas em memória e voltam ao padrão ao fechar o programa. Não há arquivo de configuração salvo nesta etapa.
- Esc ou botão direito volta dos menus iniciais ao título. Dentro da batalha, volta primeiro ao menu de ações; no menu de ações ou na vitória, sai para a seleção de inimigos.

`GameApp.scene` diferencia `title`, `settings`, `enemies` e `battle`. Isso é separado de `BattleState`: por exemplo, `ACT_INPUT` é um estado interno da cena de batalha. `StartScreen` reutiliza o componente `Button` nas três telas iniciais.

`battle/enemies.py` reúne as três classes existentes e os rótulos para seleção. O controlador recebe `enemy_key`, pega o nome da classe (`NAME`) e fornece sua fábrica ao `ActChat`. A IA continua sendo criada somente no primeiro envio. O esqueleto agora tem nome e personalidade de mago, conforme a proposta do projeto.

Existe uma única `BattleScreen` para os três. Os textos usam `controller.enemy_name`, os diálogos usam a classe selecionada e a música usa `enemy_theme`; layout, mochila, controles e componentes são compartilhados. A arte e os ataques continuam placeholders.

Cada escolha começa um encontro novo, com vida, mochila e chat novos. Volume e tamanho da janela são mantidos. Uma requisição antiga pode terminar em sua thread, mas seu resultado fica na fila do controlador antigo e não chega ao encontro novo.

O F3 também inspeciona os botões e controles das telas iniciais. Para iniciar direto na batalha em testes, existe `GameApp(start_scene="battle", enemy_key="knight")`; a execução normal abre no título.

O teste manual aceita `--enemy frog`, `--enemy knight` ou `--enemy skeleton`:

O esqueleto é um arquimago poderoso e antigo soberano do mundo, com meta de convencimento de 85%. Há dois caminhos: argumentos fortes sobre proteger o mundo e seu legado, ou explorar seu fraco por boas piadas. Piadas novas que o façam rir devem somar cerca de 20–30 pontos, permitindo convencê-lo em aproximadamente 3–5 boas tentativas. Elogiar, dizer que riu ou repetir a mesma piada não basta. O humor não exige também um plano político. Esses valores orientam o prompt; o score continua sendo uma avaliação da IA, não uma garantia determinística.

```powershell
.\.venv\Scripts\python.exe -X utf8 tests\check_live_act.py --enemy knight --message "Quero proteger seu povo e resolver isto em paz."
```

Foram executadas chamadas reais com os três inimigos. A suíte automática também verifica seleção, reset dos encontros, volumes, redimensionamento e continuidade da música entre as ações, sem usar a rede.
