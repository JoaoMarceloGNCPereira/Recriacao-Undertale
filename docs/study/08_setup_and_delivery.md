# 8. Inicializadores, configuração, empacotamento e recursos

## run.bat

Atalho Windows para abrir scripts/run.ps1 usando PowerShell.
`%~dp0` representa a pasta do próprio BAT; as aspas permitem caminhos com espaços.
`@echo off` evita imprimir os comandos antes de executá-los.

Não contém o jogo nem é executável independente do Python: prepara a execução do
código-fonte. Também não encaminha automaticamente qualquer argumento adicional
digitado depois do BAT; para dimensões personalizadas, a execução direta de Main.py
é o caminho documentado.

## test_act.bat

Chama o mesmo preparador com EntryPoint scripts/act_console.py.
`if errorlevel 1 pause` mantém a janela de terminal aberta em caso de falha,
permitindo ler a mensagem. O nome histórico “test_act” não significa que esse BAT
execute a suíte unittest.

## scripts/run.ps1

**Papel:** preparar a .venv e executar uma das entradas permitidas.

Resolve a raiz pela localização do script e muda para ela. Se não há Python na
.venv, usa o launcher py para criá-la. Depois verifica se o interpretador está na
faixa 3.12–3.14, instala requirements.txt e chama a entrada.

ValidateSet limita as entradas suportadas a Main.py e scripts/act_console.py.
O parâmetro Message permite uma mensagem única no teste de terminal.

O operador `&` executa o caminho guardado na variável. `$LASTEXITCODE` traz o resultado
do programa externo; o script verifica erros de criação e instalação.

Ter .venv não significa que o Python global recebeu as mesmas bibliotecas.
Usar explicitamente o Python dessa pasta impede o erro clássico de instalar
dotenv em um interpretador e rodar o jogo por outro.

A faixa 3.12–3.14 é o contrato testado deste projeto. Não é uma afirmação de que
Pygame só existe para Python 3.12.

## scripts/act_console.py

**Papel:** exercitar conversa real sem a interface gráfica.

Acrescenta a raiz a sys.path para resolver os imports quando iniciado de scripts/.
Cria Knight e recebe texto por input() ou por --message. A conversa termina por
/sair, convencimento ou modo de mensagem única.

O input() bloqueante aqui é aceitável porque é um programa de terminal.
Esse código não está sendo usado dentro do loop do Pygame.
Tratamentos de interrupção e erro encerram de forma compreensível; a chave é
substituída no detalhe de erro quando presente.

Esse script acessa a API de verdade, depende de configuração e pode consumir cota.

## requirements.txt, requirements-dev.txt e requirements-build.txt

| Arquivo | Papel |
|---|---|
| requirements.txt | Dependências para jogar: pygame-ce, google-genai e python-dotenv. |
| requirements-dev.txt | Inclui as dependências do jogo e Black para formatação. Não é necessário para o professor jogar. |
| requirements-build.txt | Inclui as dependências do jogo e fixa PyInstaller 6.22.0 para empacotar. |

`-r requirements.txt` reaproveita outro arquivo de requisitos.
`>=2.5,<3` é uma faixa, não uma versão exatamente travada.
`==6.22.0` fixa uma versão. Dependências indiretas também são instaladas pelo pip.

pygame-ce é a distribuição instalada; o nome usado em import continua sendo pygame.
A integração usa o SDK google-genai, não um modelo de IA treinado localmente.
python-dotenv interpreta o arquivo de configuração e o disponibiliza ao ambiente.

## pyproject.toml

Configura o Black: limite de 88 caracteres, versões-alvo de Python e exclusão da
.venv. Neste projeto não é um script do jogo nem um manifesto completo de instalação
do aplicativo. Formatar não muda a mecânica por si só.

## .env e .env.example

.env guarda configuração local para o ACT: GEMINI_API_KEY e GEMINI_MODEL.
.env.example mostra os nomes esperados com valor de exemplo para a chave.

A chave identifica o acesso à API; não é o modelo nem os pesos de uma rede neural.
O modelo é escolhido pelo nome em GEMINI_MODEL. As strings reais da chave não
fazem parte deste material de estudo.

No código-fonte, o arquivo fica na raiz. Nos pacotes, fica ao lado do EXE ou do .app.
As cópias privadas para o professor receberam esse arquivo depois da geração
pública. O script normal de build deliberadamente não o adiciona.

## .gitignore

Diz ao Git quais arquivos não versionar como conteúdo novo: ambiente virtual, .env,
caches, configuração da IDE, build, dist e capturas geradas.

Não apaga os arquivos, não os impede de funcionar e não remove automaticamente um
arquivo que já estava versionado anteriormente. É uma regra de controle de versão.

## .gitattributes

Marca PDF, PPTX, PNG, TTF, MP3, WAV e OGG como binários.
Isso evita que o Git tente converter suas quebras de linha entre Windows e outros
sistemas. Essa conversão faz sentido para certos textos, mas corromperia recursos
binários ou sua estrutura interna.

## scripts/build.ps1

Preparador Windows: localiza o Python da .venv, instala requirements-build.txt,
chama scripts/build.py e para se qualquer etapa falhar.

Não é o programa que o professor precisa executar. É uma ferramenta para produzir
a distribuição.

## scripts/build.py

**Papel:** gerar um ZIP para o sistema em que estiver rodando e verificar o aplicativo.

`platform_label()` distingue Windows x64, Mac Intel e Apple Silicon.
Não gera o aplicativo de Mac diretamente a partir do Windows e não gera pacote Linux.

Monta uma lista de argumentos para PyInstaller com:

- onedir: aplicativo acompanhado das bibliotecas;
- windowed: sem terminal de console como janela principal;
- name AncientTales;
- add-data: imagens, efeitos, músicas e fonte;
- collect-all google.genai: componentes do SDK que podem exigir descoberta adicional;
- exclusão dos testes do SDK.

`subprocess.run(..., check=True)` espera a ferramenta externa e transforma saída
não zero em erro. Isso é uma etapa de construção, não uma animação rodando no jogo.

Copia a saída para a pasta de pacote, junto com .env.example e LEIA-ME.txt.
Recusa distribuir se encontrar um .env nesse pacote público.
No Mac, copia links simbólicos como links, necessários à estrutura do .app.

`verify_package()` apaga o relatório antigo, chama o executável com --self-test
de outra pasta e lê o JSON. Usar outra pasta detecta dependência indevida do diretório
atual. Drivers dummy permitem verificação sem janela/alto-falante visíveis.
Há timeout de 120 s, verificação do código de saída e de passed.

Ao final, compacta Windows com shutil.make_archive. No Mac, usa ditto para preservar
a estrutura, as permissões e os links internos. O ZIP é o arquivo pronto para transporte.

**Por que precisa extrair tudo:** Python e bibliotecas não são instalados no sistema
do professor, mas estão dentro do pacote e precisam acompanhar o aplicativo.
“Não precisa instalar dependências” não significa que o jogo deixou de usá-las.

**Importante para alterações:** editar config.py não edita um EXE já gerado.
O pacote contém uma cópia do programa daquela construção. Mudanças no código exigem
novo build, como aconteceu com o título.

## .github/workflows/test.yml

É automação do GitHub Actions. Em push ou pull request, executa no Linux para Python
3.12, 3.13 e 3.14: baixa o repositório, prepara Python, instala requisitos, roda smoke
test e descobre test_*.py. fail-fast false permite ver o resultado das outras versões
mesmo se uma falhar.

O YAML não participa do loop do jogo. Ele descreve tarefas para computadores do GitHub.

## .github/workflows/delivery.yml

Executa manualmente ou quando uma tag v* é enviada.
A matriz prepara Windows x64, macOS 15 Intel e macOS 15 ARM com Python 3.12.

Cada sistema instala requisitos, executa a suíte, gera o pacote, guarda o relatório
e envia o ZIP como artifact. O job release espera todos os pacotes passarem.
Em execução por tag, publica os três ZIPs e os slides usando as notas da versão.

No Mac Intel, OPENSSL_STATIC=1 e o caminho do OpenSSL do Homebrew instruem a
compilação da biblioteca cryptography a incorporar seu OpenSSL.
Isso resolveu o conflito em que a extensão da IA esperava um símbolo ausente
na outra libssl distribuída com o Python. Não é uma alteração das regras do jogo.

Artifact é um arquivo de saída de uma execução do Actions; Release é a página
de versão destinada ao download da entrega.
GH_TOKEN nesse workflow vem do token do próprio GitHub Actions, não da chave Gemini.

## Todos os recursos não Python

| Arquivo | Uso |
|---|---|
| determination.ttf | Fonte carregada pelo FontCache e usada nos slides. |
| assets/Images/img.png | Sprite de Froggit, inclusive nos padrões com o sapo visível. |
| assets/Images/img_1.png | Sprite do esqueleto; a máscara da marca é aplicada em memória. |
| assets/Images/img_2.png | Sprite dos Gêmeos Cavaleiros. |
| assets/audio/ui_click.wav | Efeito local de confirmação. |
| assets/audio/ui_select.wav | Efeito local de sucesso. |
| assets/audio/CREDITS.md | Origem e licença declaradas dos dois efeitos; distingue essas condições das músicas. |
| soundtrack/toby fox - UNDERTALE Soundtrack - 01 Once Upon a Time.mp3 | Tema dos menus. |
| soundtrack/toby fox - UNDERTALE Soundtrack - 06 Uwa!! So Temperate♫.mp3 | Tema do sapo. |
| soundtrack/toby fox - UNDERTALE Soundtrack - 46 Spear of Justice.mp3 | Tema do esqueleto neste projeto. |
| soundtrack/toby fox - UNDERTALE Soundtrack - 59 Spider Dance.mp3 | Tema dos cavaleiros neste projeto. |
| presentation/AncientTales.pptx | Slides editáveis; não é carregado pelo jogo. |
| presentation/AncientTales.pdf | Exportação dos slides; não depende da fonte instalada para preservar aparência. |
| presentation/references/attack_sketch.png | Rascunho original dos ataques do jogador. |
| presentation/references/frog_defense_sketch.png | Rascunho das defesas do sapo. |
| presentation/references/knight_defense_sketch.png | Rascunho das defesas dos cavaleiros. |
| presentation/references/skeleton_defense_sketch.png | Rascunho das defesas do esqueleto. |
| presentation/references/undertale_original_reference.png | Referência visual do Undertale original para contextualização. |

Os rascunhos e os slides documentam a criação. Não são sprites secretos usados pela
física. Animações de espada, alvo, machado, cajado e projéteis são feitas por código.

## Todos os arquivos de documentação existentes antes deste estudo

| Arquivo | Papel |
|---|---|
| README.md | Visão geral, execução, controles, links e organização. |
| docs/code_map.md | Histórico de nomes e separação dos arquivos. |
| docs/current_architecture.md | Organização atual, responsabilidades e decisões de refatoração. |
| docs/player_attacks.md | Funcionamento, controles e parâmetros dos quatro minijogos. |
| docs/enemy_defense.md | Turnos de defesa, dez padrões, movimento e dano. |
| docs/enemy_sprites.md | Carregamento das imagens e modelo compartilhado dos gêmeos. |
| docs/menu_reactions.md | Frases de reação do menu e eventos que as escolhem. |
| docs/completion.md | Funcionalidades fechadas, limites, build e diagnóstico. |
| docs/presentation_plan.md | Planejamento da fala, sequência e preparação da apresentação. |
| docs/download_instructions.txt | Texto copiado como LEIA-ME.txt para os pacotes públicos. |
| docs/release_notes.md | Descrição anexada à página de versão no GitHub. |
| presentation/README.md | Organização dos slides, fonte e referências preservadas. |

São arquivos de texto de apoio: nenhum é interpretado como regra de batalha.
Algumas contagens em relatos antigos dizem 128 testes; a suíte atual contém 130.
O comportamento é definido pelo código, e uma descrição histórica não atualiza
esse comportamento sozinha.

## Diretórios locais e arquivos gerados

- .git: histórico, referências e configuração do repositório; não é código do jogo.
- .venv: interpretador e bibliotecas de terceiros instaladas. Seus milhares de arquivos
  são dependências, não módulos autorais adicionais do AncientTales.
- build: cache, especificação gerada, relatórios, logs, cópias de aplicativos e verificações.
- dist: ZIPs prontos. dist/professor guarda as cópias com configuração da IA incluída.
- _internal no pacote Windows: Python, extensões e recursos distribuídos.
- .app no Mac: diretório especial com executável, frameworks, recursos e links internos.
- __pycache__: bytecode que Python pode recriar; não é uma segunda versão editável da lógica.
- artifacts/previews: capturas que os scripts visuais podem gerar novamente.

Esses diretórios podem conter cópias do mesmo código ou arquivos de ferramentas.
O inventário de autoria separa isso dos 81 arquivos Python do repositório.
A pasta docs/study contém a explicação de estudo acrescentada nesta etapa e não
altera a execução do programa.
