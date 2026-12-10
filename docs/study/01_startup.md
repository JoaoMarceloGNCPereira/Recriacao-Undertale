# 1. Inicialização, loop e caminhos

## O programa como um conjunto de objetos

Um arquivo Python é um módulo: um lugar onde ficam funções, classes e constantes relacionadas.
Uma classe descreve um tipo de objeto; a instância guarda os valores daquela ocorrência.
`Frog` é a classe; `Frog()` cria um sapo com vida própria. Uma função executa uma tarefa.
Um método é uma função ligada à classe ou ao objeto; `self` é a referência à instância atual.

Importar um módulo executa suas instruções de nível superior e define suas classes e funções.
Não significa chamar automaticamente todos os métodos que aparecem nele. O teste
`if __name__ == "__main__":` permite executar a entrada quando o arquivo é iniciado
diretamente, sem abrir o jogo só porque outro módulo o importou.

O fluxo normal é:

```text
run.bat -> scripts/run.ps1 -> Main.py -> GameApp.run()
                                      eventos -> update(dt) -> draw()
```

No executável, a entrada continua sendo Main.py, mas o Python e as bibliotecas já estão
no pacote. O BAT e a criação de ambiente virtual não participam dessa execução.

## Main.py

**Papel:** iniciar e finalizar o Pygame e interpretar opções de execução.
**Por que separado:** o ponto de entrada permanece curto; as regras não ficam misturadas
com argumentos e preparação de áudio.

A função `main()`:

1. Cria um `ArgumentParser`. `--width` e `--height` recebem inteiros; `--self-test`
   seleciona diagnóstico offline e `--report` escolhe o JSON de saída.
2. Usa 960×720 como padrão e recusa dimensões abaixo de 320×240.
3. Chama `pygame.mixer.pre_init()` antes de `pygame.init()`, preparando o formato do áudio.
4. Se o diagnóstico foi solicitado, chama `diagnostics.run_self_test()`.
5. Sem dimensões explícitas, reduz o tamanho padrão se ele não couber no monitor.
   O fator nunca supera 1: essa etapa reduz, mas não aumenta além do padrão.
6. Cria `GameApp((width, height))` e chama `run()`.
7. Executa `pygame.quit()` no `finally`, inclusive se acontecer um erro.

`raise SystemExit(main())` transforma o retorno da entrada em código de saída do processo.
Zero representa sucesso; um valor diferente permite que scripts e Actions detectem falhas.

**Resposta curta:** “Main.py prepara o ambiente e abre a aplicação; quem mantém o jogo
rodando é GameApp.”

## config.py

**Papel:** reunir valores comuns e o enum `Scene`.

`Scene` tem TITLE, SETTINGS, ENEMY_SELECTION e BATTLE. É um `StrEnum`: as opções têm
nomes e valores de texto. Isso evita espalhar grafias diferentes de uma mesma cena.

`GAME_TITLE = "AncientTales"` alimenta o menu inicial, a barra da janela e a descrição
da entrada. Uma alteração nesse valor muda os três lugares.

Outros valores: tamanhos oferecidos no menu; passo de volume 0,05; alvo de 60 FPS;
margem inferior para selecionar tamanhos; áudio de 44.100 amostras/s, formato -16,
dois canais e buffer de 512.

`Scene` não é o mesmo que `BattleState`: a primeira identifica a tela geral; o segundo
identifica a etapa dentro de um encontro.

**Por que constantes:** permitem ajustar números compartilhados sem procurar vários
literais no código. São uma convenção de nome em maiúsculas, não variáveis imutáveis
impostas pela linguagem.

## game.py — GameApp

**Papel:** coordenar janela, cenas, eventos, atualização e desenho.
**Colabora com:** BattleController, BattleScreen, FrontMenuScreen, Viewport, MusicPlayer,
SoundEffects, DebugInspector e AttackLauncher.

### Construção e troca de encontro

`__init__()` cria a janela redimensionável, define seu título, cria o Viewport e monta
os demais objetos. A seleção inicial de tamanhos considera o monitor.

`start_battle(enemy_key)` cria um controlador e uma tela novos. Vida, mochila, histórico
da conversa e vitória pertencem ao novo encontro. O objeto de música continua, e os
efeitos são reaproveitados; volume não precisa ser reiniciado.

`show_scene()` troca a tela geral e desativa o foco de texto da batalha.
`_update_background_music()` escolhe menu ou tema do inimigo. Pedir novamente a mesma
música não a reinicia.

### Menus iniciais

`_handle_front_menu()` recebe um MenuCommand. `_execute_menu_command()` verifica a ação
nomeada: iniciar, configurar, voltar, escolher inimigo ou ajustar uma configuração.

`_change_music_volume()` e `_change_effects_volume()` somam o passo e delegam a limitação
0–1 aos objetos de áudio. `_change_window_size()` percorre os tamanhos disponíveis.
O módulo `%` permite sair da última opção e voltar à primeira.

### Entrada, foco e inspeção

`process_event()` trata primeiro fechar janela, mudança de foco e F3. Depois encaminha
a entrada ao menu inicial ou à BattleScreen. Cliques físicos passam pela conversão do
Viewport. Clique nas faixas externas não vira clique em um componente do jogo.

`_handle_window_focus()` limpa teclas mantidas e suspende a digitação ao perder foco.
Isso evita continuar andando porque o KEYUP aconteceu com outra janela ativa.
`_toggle_inspector()` evita alternar várias vezes com a repetição de uma mesma tecla.

`_handle_debug_selection()` recebe o padrão escolhido em F3.
`_launch_debug_attack()` pode trocar de encontro, restaura HP, limpa o ataque anterior,
inicia a defesa escolhida e sai da pausa. A inspeção de atributos é de leitura; esse
atalho de teste é uma ação separada que modifica explicitamente a sessão.

### O loop

```python
dt = clock.tick(TARGET_FPS) / 1000
for event in pygame.event.get():
    self.process_event(event)
self.update(dt)
self.draw()
```

`tick(60)` limita a frequência e retorna o tempo desde o último tick em milissegundos.
A divisão converte para segundos. 60 FPS é um alvo, não uma garantia da máquina.

`update(dt)` avança a tela ativa. Não avança timers quando F3 está ligado ou a janela
está sem foco. A chamada de rede já iniciada pode terminar durante essa pausa; o
resultado fica esperando para ser recolhido.

`draw()` desenha a cena na Surface lógica, acrescenta a inspeção quando necessário
e pede ao Viewport para apresentar o frame. `close()` encerra o loop e a música.

**Por que não usar sleep para animação:** dormir no loop impediria processar teclado,
fechar janela e redesenhar. Aqui, tempo é acumulado e o programa continua passando
pelas três etapas.

**Exemplo de dt:** com velocidade de 145 pixels/s e dt de 0,02 s, o deslocamento é
2,9 pixels. Se um frame demorar mais, o deslocamento considera esse tempo maior.

## app_paths.py

**Papel:** distinguir recurso distribuído de configuração editável.

- `resource_path(name)`: parte da pasta de `__file__`. Fontes, imagens e músicas são
  localizadas sem depender da pasta de onde o usuário abriu o programa. No pacote,
  o PyInstaller ajusta `__file__` para a localização interna correspondente.
- `config_path(name)`: no código-fonte, usa a raiz; no executável Windows, usa a pasta
  do EXE; no Mac, identifica a pasta .app e procura fora dela, ao lado do aplicativo.

`getattr(sys, "frozen", False)` distingue o Python normal do programa empacotado.
O valor padrão False evita erro quando esse atributo não existe.

**Resposta curta:** “Os recursos estão dentro da distribuição; o .env fica fora do
aplicativo para poder ser configurado.”

## diagnostics.py

**Papel:** executar uma checagem curta dentro do código-fonte ou do próprio executável.

`run_self_test(report_path)` importa dependências da IA sem chamar a API, registra
o título, carrega os três sprites, instancia e desenha os dez padrões, instancia as
quatro armas e confere fonte e quantidade de faixas. Grava JSON e retorna zero ou um.

O callback `lambda damage: True` mantém a sessão de diagnóstico viva: ele não está
testando a derrota, e sim a capacidade de carregar e desenhar os componentes.
Erros ficam com tipo, mensagem e traceback para investigar falhas do pacote.

**Limite:** testar 0,9 s de cada defesa não equivale a testar toda a jogabilidade.
O diagnóstico também não garante uma resposta real do Gemini, disponibilidade da
internet ou qualidade da personalidade. O título é registrado no relatório; isso
não significa que o diagnóstico saiba sozinho qual nome o autor aprovou.

## Todos os __init__.py

Há oito arquivos: `ai/__init__.py`, `audio/__init__.py`, `battle/__init__.py`,
`battle/attacks/__init__.py`, `battle/defense/__init__.py`, `debug/__init__.py`,
`models/__init__.py` e `ui/__init__.py`.

Eles identificam pacotes regulares e atualmente contêm só uma docstring descrevendo
a pasta. Python executa a inicialização do pacote quando o importa, mas esses arquivos
não criam janela, não iniciam rede e não contêm as classes dos outros módulos.

Python também aceita namespace packages sem esse arquivo em determinadas situações;
portanto, não é correto dizer que toda pasta Python obrigatoriamente precisa dele.
Aqui ele deixa explícita a organização em pacotes.

A docstring de `battle/__init__.py` ainda fala em “primeira etapa” e “prévia dos menus”.
É uma descrição antiga: não limita o jogo nem representa a situação funcional atual.
