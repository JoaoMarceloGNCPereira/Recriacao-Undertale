# Protótipo de batalha inspirado em Undertale

Jogo em Python com Pygame: menu inicial, configurações, escolha de inimigo, conversa
com IA, mochila e vitória pacífica. Os minijogos de ataque e a defesa em bullet hell
são as próximas etapas.

## Executar

Instale Python **3.12, 3.13 ou 3.14** e abra `run.bat`. O iniciador cria a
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

## Configurar a IA

Copie `.env.example` para `.env` e preencha:

```text
GEMINI_API_KEY=sua_chave
GEMINI_MODEL=gemini-3.5-flash-lite
```

O jogo abre sem chave; ela só é necessária ao enviar uma mensagem no ACT.
A conversa exige internet e acesso ao modelo. O `.env` é ignorado pelo Git.
Reinicie o programa depois de trocar uma chave já carregada.

Se uma biblioteca não for encontrada na IDE, selecione `.venv/Scripts/python.exe`
como interpretador: instalar na `.venv` não instala no Python global.

## Controles

| Tela | Controles |
|---|---|
| Menus iniciais | Cima/baixo ou W/S; Enter, espaço ou clique confirma. |
| Configurações | Esquerda/direita ou −/+ ajustam volumes e tamanho. |
| Menu da batalha | Esquerda/direita ou A/D; Enter, espaço ou clique confirma. |
| ACT | Digitar, Backspace e Enter para enviar; limite de 300 caracteres. |
| Leitura | Enter ou clique completa a página e depois avança; esquerda relê. |
| Mochila | Cima/baixo seleciona; esquerda/direita muda de página; confirmar usa/equipa. |
| Voltar | Esc ou botão direito. No menu de ações/vitória, retorna à seleção de inimigo. |
| Inspetor | F3 liga/desliga. Mostra retângulos e atributos sem editar os objetos. |

As configurações ficam em memória durante a execução. A tela lógica é 640×480,
ampliada proporcionalmente com faixas externas quando necessário. Os cliques
também são convertidos para coordenadas lógicas.

## O que já funciona

- A mesma tela de batalha para Froggit, cavaleiro e esqueleto arquimago.
- ACT real, sem bloquear a janela; texto progressivo, quebra de linhas e páginas.
- MERCY verde-água após a aceitação do inimigo, com confirmação para poupar.
- Mochila paginada com quantidade, durabilidade, poções e equipamento.
- Flash e efeito sonoro distinguindo ação bem-sucedida de ação indisponível.
- Música em loop durante toda a batalha, sem reiniciar ao trocar de ação.
- Inspeção F3 de painéis, texto, botões e atributos dos itens.

Froggit exige 30% de convencimento, o cavaleiro 70% e o esqueleto 85%.
O arquimago tem um fraco por boas piadas. As avaliações vêm da IA e podem variar.

Poções aplicam cura e bônus existentes; a cura respeita o HP máximo. Armas
permanecem na mochila ao equipar; confirmar a arma equipada a desequipa.
Sem arma válida, o tipo de ataque é `sword`. O FIGHT ainda apresenta apenas
esse tipo: não há ataque, desgaste automático nem defesa implementados.

## Organização do código

```text
Main.py                    Entrada do programa e argumentos
game.py                    Loop, cenas e execução dos comandos
config.py                  Cenas e valores compartilhados
app_paths.py               Caminhos de recursos e configuração
models/                    Jogador, inimigos, itens e mochila
battle/                    Regras do encontro e conversa em background
ai/                        Cliente Gemini e processamento do score
audio/                     Música e efeitos
ui/                        Layout, componentes e telas
debug/                     Inspetor visual de leitura
scripts/                   Preparação do ambiente e ACT de terminal
tests/                     Testes automáticos e verificações manuais
docs/                      Guias de estudo e apresentação
legacy/                    Protótipos antigos fora da execução atual
assets/, soundtrack/       Efeitos e músicas
```

Comece a leitura por `Main.py` → `game.py` → `battle/controller.py`.
A interface descreve a intenção com `MenuCommand`; o jogo executa uma
`MenuAction` nomeada, sem depender de “botão 0” ou “botão 3”.

- [Mapa do código e guia da refatoração](docs/code_map.md): responsabilidades,
  nomes novos, exemplo do menu e motivo das mudanças.
- [Guia da apresentação](docs/presentation_guide.md): funcionamento, perguntas
  prováveis, demonstração e próximas etapas.
- [Protótipos históricos](legacy/README.md): referências que não são importadas
  pelo jogo.

## Verificar

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
.\.venv\Scripts\python.exe tests\smoke_test.py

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

## Formatação para desenvolvimento

Black é opcional e não é necessário para jogar:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m black --check .
```

A configuração em `pyproject.toml` exclui `legacy/` e o ambiente virtual.
As classes usam `PascalCase`; funções, variáveis e arquivos ativos seguem
`snake_case`. `Main.py` permanece como ponto de entrada conhecido.

## Áudio e recursos

Música: 01 nos menus iniciais; 06 no sapo; 59 no cavaleiro; 46 no esqueleto.
O fundo usa `pygame.mixer.music`; os efeitos curtos usam `Sound`.
Volumes padrão: música 0.25 e efeitos 0.45, alteráveis nas configurações.

Os efeitos 8-bit de Fupi têm [créditos e licença em assets/audio/CREDITS.md](assets/audio/CREDITS.md).
As faixas de UNDERTALE foram fornecidas pelo responsável pelo projeto; a licença
CC0 dos efeitos não se aplica às músicas.

O executável futuro precisará incluir a fonte, `assets/` e `soundtrack/`.
A chave ficará externa ao pacote. Os caminhos já estão preparados, mas um build
ainda precisa ser gerado e validado em uma máquina sem Python.
