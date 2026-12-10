# 7. Música, efeitos e ferramentas de teste visual

## audio/music.py — MusicPlayer

**Papel:** manter uma faixa de fundo em streaming, independente dos sons curtos.

O construtor busca MP3 pelo número no nome do arquivo: menu 01, sapo 06,
gêmeos 59 e mago 46. Busca por padrão aceita os nomes completos originais.
Volume inicial é 0,25.

`play(theme)`:

1. Sem mixer, retorna False.
2. Tema desconhecido tenta menu.
3. Se já toca o mesmo tema, retorna True sem recarregar.
4. Se esse tema já falhou, não repete a tentativa a cada frame.
5. Carrega a faixa, aplica volume e toca com `loops=-1`, com entrada de 250 ms.

Isso explica por que trocar ACT por FIGHT contra o mesmo inimigo não reinicia a música.
Quem pede o tema é GameApp conforme cena/inimigo, não cada botão.

`set_volume()` limita a fração entre zero e um e aplica ao stream.
`stop()` para a música e limpa o tema atual.
`last_error` guarda falhas para diagnóstico sem derrubar a janela.

Streaming não significa baixar música da internet: o arquivo é local e é reproduzido
progressivamente, em vez de virar um Sound curto inteiro em memória.

## audio/sound_effects.py — SoundEffects

**Papel:** carregar sons curtos uma vez e reproduzi-los sem esperar terminar.
Volume inicial é 0,45. Confirmar e sucesso normalmente usam WAV; erro usa bip gerado.

O construtor inicializa o mixer se preciso e verifica o formato de amostra.
Primeiro cria reservas para confirm (660 Hz/0,06 s), success (880 Hz/0,10 s)
e error (220 Hz/0,14 s). Depois tenta substituir as duas primeiras pelos WAV locais.

### Como o bip é construído

`array("h")` armazena inteiros de 16 bits com sinal.
`count = int(rate * duration)` calcula quantas amostras cabem na duração.

Para cada amostra:

```text
valor = amplitude × fade × seno(2π × frequência × índice / taxa)
```

O seno define a oscilação; frequência define a altura do som; amplitude participa
da intensidade. O mesmo valor é copiado para os canais, e `tobytes()` alimenta
`pygame.mixer.Sound(buffer=...)`.

O fade escolhe o menor entre 1, subida inicial e descida final.
`min(1, ...)` impede ultrapassar o nível máximo; os `max(1, denominador)` evitam
divisão por zero ou uma rampa com denominador inadequado. A intenção é suavizar
as bordas e reduzir estalos, não produzir um novo formato de áudio.

`set_volume()` atualiza todos os Sound. `play(name)` inicia a reprodução e retorna:
o mixer se encarrega dela em segundo plano. Não cria uma Thread Python por clique.

Sem dispositivo, ou com formato inesperado, o jogo pode funcionar silenciosamente.
Arquivo WAV ausente ou inválido mantém o bip de reserva.

## debug/inspector.py — DebugInspector

**Papel:** apresentar limites e atributos escolhidos dos componentes quando F3 está ligado.

`add()` registra nome, cópia do retângulo e dicionário de dados.
`collect(screen)` reconstrói as regiões visíveis no estado atual.

Quando uma tela oferece `debug_regions()`, usa esse contrato. Para BattleScreen,
coleta explicitamente painel, inimigo, status, botões e os componentes da etapa ativa.
Na mochila, `vars(item)` fornece os atributos simples da instância selecionável.

Não percorre indiscriminadamente todos os objetos do Python. Não entra no cliente
de API para mostrar chave ou todo o histórico interno. Também não é um editor
de propriedades: passar o mouse não cura, equipa ou envia mensagem.

`find_at(position)` filtra as regiões que contêm o mouse e ordena pela área.
A menor fica como alvo principal e as maiores continuam contornadas.
Isso permite ver o item dentro da lista e da área maior.

`_place_tooltip()` tenta posições ao redor do alvo, mantém a caixa nos limites
e escolhe uma opção que minimize sobreposição e cobertura do cursor.
Não é um sistema de layout geral; é uma heurística simples.

`draw()` mostra contornos e uma linha por atributo. Texto longo é abreviado no
tooltip, sem modificar o valor original. `hovered` e `tooltip_rect` são estado visual.

F3 pausa atualização e bloqueia as ações normais no GameApp. O inspetor precisa
coletar depois que a tela tiver sido desenhada, porque o retângulo efetivo do
sprite é conhecido nessa etapa.

**Limite:** um retângulo de inspeção representa uma região envolvente. Ele não prova
que todos os pixels dentro dela causam colisão, especialmente nas diagonais.

## debug/attack_launcher.py — AttackLauncher

**Papel:** dez botões laterais para iniciar qualquer padrão sem depender de sorteio.

O construtor percorre PATTERNS e cria duas colunas de cinco botões.
`labels` traduz nomes de classes para rótulos curtos como CHUVA ou FINCADAS.

`handle_event()` só retorna escolha para clique esquerdo válido, na forma
`(enemy_key, pattern_class)`. `draw()` só apresenta os atalhos.

GameApp decide quando encaminhar eventos a esse objeto: apenas na batalha com F3.
Ao confirmar, `_launch_debug_attack()` restaura vida, pode criar outro encontro
e inicia o padrão. Portanto:

- o inspetor de atributos é de leitura;
- o lançador é uma ferramenta de teste que modifica a sessão deliberadamente;
- nenhum desses dois faz parte da progressão normal do combate.

## Uma interação observável

Ao consumir uma poção: a mochila muda no modelo; InventoryView pisca pela identidade
do item e mostra o aviso; SoundEffects toca sucesso. Durante F3, o clique de inspeção
não executa essa ação. São caminhos diferentes no encaminhamento de eventos.
