# Recriação de Undertale

Protótipo de um jogo inspirado em Undertale, feito com Python e Pygame.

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

A janela principal desta etapa é uma prévia da interface: os quatro botões abrem explicações do espaço reservado a cada ação. Ainda não há combate, inventário, digitação gráfica ou chamadas à IA nessa janela. O script `test_act.py` continua separado para testar a conversa real.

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
| `battle/controller.py` | Estado da prévia e dados demonstrativos de vida/jogador. |

`Buttons.py` e `Renderer.py` são os protótipos antigos e foram marcados como legados para comparação; o novo `Main.py` não os importa. `BattleSystem.py`, `Entities.py` e a integração de IA serão conectados à interface em etapas posteriores, sem alterar suas regras nesta etapa.

### Eventos e estado, como na calculadora

O padrão continua sendo `for event in pygame.event.get()`: receber os eventos disponíveis e seguir desenhando, sem usar `input()` dentro do loop gráfico. `ActionMenu.handle_event()` recebe `KEYDOWN`, `MOUSEMOTION` e `MOUSEBUTTONDOWN` e devolve uma ação quando ela é confirmada. Segurar o mouse não repete cliques a cada frame.

O controlador passa de `PLAYER_MENU` para `ACTION_PREVIEW`. A prévia mostra um texto e recebe Esc ou botão direito para voltar; ela não executa a mecânica futura. Só o menu ativo recebe navegação entre ações. Na prévia, as setas navegam pelo texto. Esse controle de foco será importante no ACT, para a digitação não ativar outras partes da tela.

Na etapa de entrada de texto, seguiremos esse mesmo modelo. `KEYDOWN` cuidará de Enter e Backspace; `TEXTINPUT` será usado para o texto digitado, incluindo acentos. O envio à IA ficará em background, enquanto o loop continuará desenhando. Essa parte ainda não foi implementada.

### Verificações desta etapa

```powershell
.\.venv\Scripts\python.exe tests\smoke_test.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
```

Os testes verificam alinhamento, separação entre regiões, conversão do mouse em cinco tamanhos de janela, cliques nas faixas externas, navegação circular, confirmação/retorno e desenho após redimensionamento. Eles rodam sem chave de IA e sem abrir uma janela visível.

## Texto: segunda etapa

Abra a janela e escolha **ACT** para experimentar uma fala local longa. Ela não vem da IA: serve para verificar a leitura antes de acrescentar rede e entrada de texto.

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

O texto de demonstração continua em `battle/controller.py`. Quando ligarmos a IA, poderemos entregar sua resposta ao mesmo `set_text()`; não será necessário refazer paginação ou animação. A próxima etapa será a barra de entrada usando os eventos do Pygame, no estilo da calculadora.

Os testes também verificam palavras muito longas, acentos, quebras explícitas, texto vazio, preservação do conteúdo nas páginas, velocidade por tempo, avanço/retorno e botão direito. O teste gráfico agora atualiza a animação antes de desenhar a prévia.
