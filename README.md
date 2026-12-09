# Protótipo de batalha inspirado em Undertale

Desenvolvi um jogo de batalhas em Python com pygame-ce, inspirado em Undertale.
O projeto reúne conversa com IA, mochila, quatro minijogos de ataque e defesa em
bullet hell com dez padrões. O encontro termina por combate, misericórdia ou derrota.

## Execução

O ambiente usa Python **3.12, 3.13 ou 3.14**. O iniciador `run.bat` cria a
`.venv`, instala `requirements.txt` e abre `Main.py`.

```powershell
# Instalação manual
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe Main.py

# Tamanho inicial personalizado
.\.venv\Scripts\python.exe Main.py --width 1280 --height 720
```

Os atalhos `run.bat` e `test_act.bat` continuam na raiz. O código de preparação
fica em `scripts/run.ps1`; a conversa de terminal, em `scripts/act_console.py`.

## Configuração da IA

As configurações ficam em `.env`, criado a partir de `.env.example`:

```text
GEMINI_API_KEY=sua_chave
GEMINI_MODEL=gemini-3.5-flash-lite
```

O jogo abre sem chave; ela só é necessária ao enviar uma mensagem no ACT.
A conversa exige internet e acesso ao modelo. O `.env` é ignorado pelo Git.
A troca de uma chave carregada passa a valer na próxima execução.

O interpretador do projeto é `.venv/Scripts/python.exe`. Bibliotecas instaladas
nesse ambiente não são instaladas automaticamente no Python global da máquina.

## Controles

| Tela | Controles |
|---|---|
| Menus iniciais | Cima/baixo ou W/S; Enter, espaço ou clique confirma. |
| Configurações | Esquerda/direita ou −/+ ajustam volumes e tamanho. |
| Menu da batalha | Esquerda/direita ou A/D; Enter, espaço ou clique confirma. |
| ACT | Digitar, Backspace e Enter para enviar; limite de 300 caracteres. |
| Leitura | Enter ou clique completa a página e depois avança; esquerda relê. |
| Mochila | Cima/baixo seleciona; esquerda/direita muda de página; confirmar usa/equipa. |
| Espada | Enter, espaço ou clique no painel confirma a posição do golpe. |
| Arco | Setas/WASD movem a mira, com oscilação; Enter/espaço dispara. |
| Machado | Cima/baixo ou W/S ajustam a altura; Enter/espaço lança. |
| Cajado | Esquerda/direita ou A/D movem; Enter/espaço lança três projéteis. |
| Defesa | Setas/WASD; no sapo saltitante, cima/W/espaço pula. Esc não cancela a fase. |
| Voltar | Esc ou botão direito. No menu de ações/vitória, retorna à seleção de inimigo. |
| Inspetor | F3 liga/desliga. Mostra retângulos e atributos sem editar os objetos. |

No F3 da batalha, botões temporários nas laterais iniciam qualquer um dos dez
padrões inimigos. Clicar restaura o HP e sai da pausa para testar imediatamente.

Ataques podem ser cancelados antes de disparar. Após o disparo ou o fim do tempo,
a confirmação do resultado libera a continuação. F3 e perda de foco pausam a ação.

As configurações ficam em memória durante a execução. A tela lógica é 640×480,
ampliada proporcionalmente com faixas externas quando necessário. Os cliques
também são convertidos para coordenadas lógicas.

## Funcionalidades

- A mesma tela de batalha para Froggit, cavaleiro e esqueleto arquimago.
- Sprites de Froggit, Gêmeos Cavaleiros e esqueleto, com escala proporcional.
- ACT real, sem bloquear a janela; texto progressivo, quebra de linhas e páginas.
- MERCY verde-água após a aceitação do inimigo, com confirmação para poupar.
- Mochila paginada com quantidade, durabilidade, poções e equipamento.
- Flash e efeito sonoro distinguindo ação bem-sucedida de ação indisponível.
- Música em loop durante toda a batalha, sem reiniciar ao trocar de ação.
- Inspeção F3 de painéis, texto, botões e atributos dos itens.
- FIGHT com espada, arco, machado e cajado, dano por precisão e desgaste.
- Cajado com bônus de +10%/+20% por atingir dois/três alvos diferentes na rajada.
- Defesa: três padrões do sapo, três do cavaleiro e quatro do esqueleto.
- Invulnerabilidade de 0,9 s após dano, poções de defesa e tela de derrota.

Froggit exige 30% de convencimento, o cavaleiro 70% e o esqueleto 85%.
O arquimago tem um fraco por boas piadas. As avaliações vêm da IA e podem variar.

Poções aplicam cura e bônus existentes; a cura respeita o HP máximo. Armas
permanecem na mochila ao equipar; confirmar a arma equipada a desequipa.
Sem arma válida, o ataque usa a espada padrão. Cada tentativa concluída desgasta
5% da durabilidade máxima da arma, mesmo se errar; cancelar antes não desgasta.
Depois do resultado, começa a defesa se o inimigo ainda vive. ACT sem rendição
também leva à defesa após a leitura; usar poções leva à defesa ao sair da mochila.

## Organização do código

```text
Main.py                    Entrada do programa e argumentos
game.py                    Loop, cenas e execução dos comandos
config.py                  Cenas e valores compartilhados
app_paths.py               Caminhos de recursos e configuração
models/                    Jogador, inimigos, itens e mochila
battle/                    Regras do encontro e conversa em background
battle/attacks/            Um minijogo por arma e resultado de precisão
ai/                        Cliente Gemini e processamento do score
audio/                     Música e efeitos
ui/                        Layout, componentes e telas
debug/                     Inspetor visual de leitura
scripts/                   Preparação do ambiente e ACT de terminal
tests/                     Testes automáticos e verificações manuais
docs/                      Funcionamento, arquitetura e planejamento
legacy/                    Localização do snapshot dos protótipos retirados
assets/, soundtrack/       Efeitos e músicas
```

O fluxo principal segue `Main.py` → `game.py` → `battle/controller.py`.
A interface descreve a intenção com `MenuCommand`; o jogo executa uma
`MenuAction` nomeada, sem depender de “botão 0” ou “botão 3”.

- [Histórico da organização](docs/code_map.md): responsabilidades,
  nomes novos, exemplo do menu e motivo das mudanças.
- [Planejamento da apresentação](docs/presentation_plan.md): ordem da fala,
  divisão dos dois minutos, demonstração e notas para perguntas.
- [Ataques do jogador](docs/player_attacks.md): controles, fórmulas, organização
  e mudanças necessárias para compartilhar a vida com o ACT.
- [Defesa e ataques inimigos](docs/enemy_defense.md): dez padrões, gravidade,
  colisões, invulnerabilidade, turnos e derrota.
- [Sprites e Gêmeos Cavaleiros](docs/enemy_sprites.md): carregamento, escala,
  máscara da imagem e personalidade compartilhada.
- [Fechamento funcional e executável](docs/completion.md): rendição por força,
  verificação do pacote e geração da versão Windows.
- [Organização atual](docs/current_architecture.md): mapa do código, docstrings,
  partes retiradas e verificação da preservação dos registros de progresso.
- [Imagens para os slides](artifacts/presentation/README.md): seis capturas
  selecionadas, numeradas e acompanhadas de legendas.
- [Protótipos históricos](legacy/README.md): localização do snapshot e dos arquivos
  retirados da execução atual.

## Verificação

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
.\.venv\Scripts\python.exe tests\smoke_test.py
.\.venv\Scripts\python.exe tests\check_player_attacks.py
.\.venv\Scripts\python.exe tests\check_enemy_defense.py

# Comparação visual local, opcional (referência Windows/Pygame-ce 2.5.8)
.\.venv\Scripts\python.exe tests\check_visual_parity.py tests\fixtures\visual_baseline_windows.json
```

Os testes automáticos usam tela e áudio virtuais e respostas controladas, sem
chamar a API. O teste manual abaixo envia uma mensagem real e usa a cota da IA:

```powershell
.\.venv\Scripts\python.exe -X utf8 tests\check_live_act.py --enemy knight --message "Podemos negociar a paz?"
```

O GitHub Actions está configurado para executar a suíte em Python 3.12–3.14.
A comparação pixel a pixel é local: versões diferentes de SDL/fontes podem
produzir pixels diferentes em outras máquinas, sem indicar mudança nas regras.
As capturas dos ataques são salvas em `artifacts/previews/`.

## Formatação para desenvolvimento

Black é opcional e não é necessário para jogar:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m black --check .
```

A configuração em `pyproject.toml` exclui o ambiente virtual.
As classes usam `PascalCase`; funções, variáveis e arquivos ativos seguem
`snake_case`. `Main.py` permanece como ponto de entrada conhecido.

## Áudio e recursos

Música: 01 nos menus iniciais; 06 no sapo; 59 no cavaleiro; 46 no esqueleto.
O fundo usa `pygame.mixer.music`; os efeitos curtos usam `Sound`.
Volumes padrão: música 0.25 e efeitos 0.45, alteráveis nas configurações.

Os efeitos 8-bit de Fupi têm [créditos e licença em assets/audio/CREDITS.md](assets/audio/CREDITS.md).
Usei faixas de UNDERTALE, de Toby Fox; a licença CC0 dos efeitos não se aplica
às músicas.

O script `scripts/build.ps1` gera a distribuição Windows em `dist/`.
O executável é `dist/BattlePrototype/BattlePrototype.exe` e depende da pasta
`_internal/` que o acompanha. O ZIP contém essa distribuição completa.
A execução por `run.bat` usa o código-fonte e não depende de `dist/`.
A chave permanece externa, em `.env` ao lado do EXE. O funcionamento do pacote
e sua verificação estão descritos em [Distribuição e verificação](docs/completion.md).
