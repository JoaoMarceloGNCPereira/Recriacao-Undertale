# 4. Interface: medidas, componentes e eventos

## ui/layout.py — BattleLayout

**Papel:** declarar as medidas da batalha em coordenadas lógicas de 640×480.
A janela padrão tem 960×720, mas os componentes continuam pensando em 640×480.

O construtor define área do inimigo, caixa de diálogo, status, painel de botões,
caixa ACT, entrada de texto, inventário e painel de ataque. ACT e mochila ocupam
uma região mais alta; a barra de texto é calculada a partir da área interna.

A posição não depende da resolução física. Trocar tamanho de botão acontece aqui;
trocar a ampliação da tela acontece no Viewport.

## ui/panel.py — Panel

**Papel:** um retângulo com padding, borda e cor, reaproveitado em vários componentes.

- `rect`: região externa.
- `content_rect`: recua de cada lado `padding + border_width`.
- `row_rects(count, gap)`: distribui retângulos igualmente na área interna.
- `draw()`: pinta fundo e, se a largura for positiva, a borda.

Se o recuo é 10, é preciso diminuir 20 da largura: há dez à esquerda e dez à direita.
Por isso aparece `inflate(-2 * inset, -2 * inset)`.

A distribuição usa divisões inteiras das fronteiras de cada célula; assim, restos
de divisão não se acumulam e empurram o último botão para fora. O menu de 576 pixels,
com quatro células e três espaços de 32, deixa 480 pixels para os quatro botões:
120 para cada.

**Relação com web:** Panel ajuda a reutilizar geometria, mas não é uma implementação
de DOM, CSS ou flexbox completo. Não possui uma árvore automática de filhos que
se reposiciona sozinha. BattleLayout calcula os retângulos; Button contém um Panel.

## ui/viewport.py — Viewport

**Papel:** ampliar a imagem lógica mantendo proporção e converter o mouse de volta.

`canvas` é uma Surface de 640×480. `resize()` escolhe o menor dos fatores largura e
altura disponíveis. A imagem é centralizada e pode sobrar espaço nas laterais ou
em cima e embaixo: essas faixas são letterboxing.

Exemplo: numa janela 1280×720, o fator é 1,5. O jogo ocupa 960×720 e começa no x=160.
Um clique físico em (640, 360) vira lógico (320, 240), o centro.

`to_logical()` primeiro desconta a faixa e depois divide pela escala. Fora da região
visível do jogo devolve None. Desenho e hitbox ficam alinhados porque usam a mesma
transformação.

`present()` limpa a janela, usa `pygame.transform.scale()`, copia a imagem e chama
`pygame.display.flip()`. Esse tipo de escala preserva bordas duras, sem suavização.

**Limite:** os painéis não ganham mais conteúdo em monitor maior. É a mesma composição
ampliada. Escala fracionária pode dar larguras diferentes a pixels ampliados, mas não
muda as coordenadas lógicas nem a proporção geral.

## ui/theme.py — funções e FontCache

**Papel:** cores, fonte e espaçamento compartilhados.

`FontCache.get_font(size)` guarda um objeto Font por tamanho em um dicionário.
Evita abrir o TTF a cada frame. Se o arquivo faltar, usa a fonte padrão do Pygame.

`WORD_SPACING = 3` acrescenta três pixels a cada espaço nos textos desenhados pelo helper.
`measure_text()` mede com essa regra; `draw_spaced_text()` desenha palavra por palavra
com a mesma regra. Medir de um jeito e desenhar de outro quebraria as linhas errado.

O TTF não foi modificado. Trechos que usam `font.render()` diretamente não recebem
automaticamente o espaçamento extra. O helper é usado sobretudo no diálogo,
na entrada e na mochila.

## ui/menu_commands.py — MenuAction e MenuCommand

MenuAction enumera intenções dos menus iniciais: iniciar, configurar, voltar,
selecionar inimigo e ajustar música, efeitos ou janela.

MenuCommand é uma dataclass com ação, ajuste e chave opcional do inimigo.
Dataclass gera tarefas repetitivas como o construtor e representação do objeto.

`MenuCommand(MenuAction.ADJUST_MUSIC_VOLUME, adjustment=-1)` significa diminuir.
O controlador do aplicativo não precisa saber que “volume é o botão de índice zero”.
Índice ainda existe para seleção visual, mas deixa de definir a regra no GameApp.

## ui/button.py — Button e draw_heart

Button reúne rótulo, Panel e timer de destaque. Não abre telas nem aplica efeitos.

`rect` é uma property que expõe o mesmo retângulo usado no desenho.
`contains()` testa clique nesse retângulo e aceita None como “fora do jogo”.
`flash()` inicia 0,18 s de destaque; `update(dt)` reduz o timer.

As cores têm prioridade: disponível usa verde-água, selecionado amarelo e normal
laranja; durante o flash, azul substitui temporariamente a cor. Depois o estado
normal determina a cor outra vez.

`draw_heart()` monta um polígono e escala seus pontos. Esse coração é um marcador
de seleção: não tem velocidade, HP ou colisão. O coração jogável é a classe Heart.

## ui/menu.py — ActionMenu

**Papel:** seleção das quatro ações da batalha: FIGHT, ACT, ITEM e MERCY.

`selected_index` identifica o cursor. As setas e A/D usam módulo para circular.
Mouse move o mesmo cursor; Enter, espaço ou clique esquerdo confirmam e devolvem
o rótulo da ação. Ausência de confirmação retorna None.

`button_for_action()` procura pelo rótulo, evitando depender de MERCY ser sempre
o quarto botão. `update()` avança flashes. `draw()` informa quais botões estão
selecionados e se MERCY está disponível; não decide a rendição.

## ui/front_menu_screen.py — FrontMenuScreen

**Papel:** construir e desenhar título, seleção de inimigo e configurações.

`show(page)` monta listas correspondentes de botões e MenuCommands. A seleção
de inimigo vem de ENEMIES, reutilizando perfis. A tela inicial usa GAME_TITLE.
O subtítulo “Prototipo de batalhas” é outro texto, escrito diretamente em draw();
alterar o nome em config.py não reescreve todos os textos da interface.

`selected_command()` devolve uma intenção com ajuste. `handle_event()` trata
navegação vertical, confirmação, ajustes por esquerda/direita e botões +/−.
Repetição de KEYDOWN é ignorada nesse menu para não confirmar repetidamente.

`draw()` escolhe cabeçalho, mostra valores de volume e tamanho e desenha os botões.
`_center_text()` centraliza usando o retângulo do texto. `debug_regions()` fornece
ao F3 retângulos e dados escolhidos para inspeção.

Mudar o texto de um botão de volume no desenho altera apresentação, não o volume.
A mudança real foi solicitada pelo comando e aplicada no GameApp.

## ui/text_box.py — TextBox

**Papel:** receber texto pronto, quebrar em linhas, separar em páginas e revelar letras.

O construtor calcula altura da linha e quantidade de linhas por página, reservando
espaço para rodapé. `max(1, ...)` mantém pelo menos uma linha.

`_wrap_lines()` considera largura medida, palavras e quebras de parágrafo.
Uma palavra enorme é partida em pedaços que cabem. Espaços consecutivos entre palavras
são normalizados pela separação; a preservação não é uma cópia byte a byte do original.

`set_text()` prepara as páginas e reinicia a leitura.
As properties `page_text`, `page_complete` e `has_next_page` representam o estado atual.

A animação padrão é de 90 caracteres/s. `visible_characters` é float:
`update(dt)` acrescenta `90 * dt`; `draw()` fatia o texto com a parte inteira.
Isso acumula frações em vez de perder movimento em frames curtos.

`advance_or_complete_page()` tem três resultados:
primeiro completa a digitação; depois muda de página; na última já completa,
retorna True para informar ao chamador que a leitura terminou.
`previous_page()` mostra a página anterior completa.

`draw()` usa clipping: só a região da caixa recebe pixels. Guarda e restaura o
clip anterior para não cortar elementos desenhados depois. Rodapé, contador e setas
explicam a navegação. Não consulta a IA nem usa sleep.

## ui/text_input.py — TextInput

**Papel:** editar uma linha de texto no final, com limite de 300 caracteres.

`TEXTINPUT` entrega caracteres, inclusive acentos. `KEYDOWN` cuida de comandos:
Backspace apaga e Enter devolve a mensagem não vazia. Isso separa texto digitado
de teclas de controle. Não existe avaliação de código com eval.

`handle_event()` preserva o rascunho; o chamador decide quando limpar.
`clear()` apaga texto e reinicia cursor. `update(dt)` cria um ciclo de um segundo
para o piscar, sem temporizador bloqueante.

`draw()` recorta a visualização à direita: se a frase for maior que o campo,
mostra seu final, mas mantém o conteúdo inteiro em self.text.
Não há seleção de texto nem cursor móvel no meio da frase: é edição simples no final.

A BattleScreen ativa `pygame.key.start_text_input()` só no estado de digitação e
desativa ao sair ou inspecionar. O input não fica capturando texto em outras telas.

## ui/inventory_view.py — InventoryView

**Papel:** apresentar Backpack e devolver o índice confirmado. Não consome poções.

Há três linhas por página. A página é `selected_index // rows_per_page`.
A linha dentro dela é o resto `%`. `change_page()` tenta preservar a linha,
limitando a seleção ao tamanho real da lista.

`keep_selection_in_bounds()` corrige seleção depois que a última unidade desaparece.
Mochila vazia continua com índice de apresentação zero, mas não tenta acessar item zero.

`handle_event()` recebe setas/WASD, confirmação, cliques em páginas e linhas.
`flash()` guarda o **objeto** utilizado; não só o índice. `update()` termina o destaque.

`_draw_item_rows()` apresenta nome, quantidade, durabilidade e EQ na arma equipada.
`_fit_text()` abrevia apenas o rótulo visual; não renomeia o modelo.
`_draw_action_message()` mostra o aviso da última ação ou a dica do item.
`_draw_page_navigation()` desenha contador e setas válidas.

## ui/enemy_sprite.py — EnemySprite

**Papel:** carregar uma imagem do inimigo e encaixá-la sem distorção.

O registro associa frog a img.png, skeleton a img_1.png e knight a img_2.png.
A imagem passa para uma Surface preta; no esqueleto há uma máscara preta na região
da marca d'água. Não modifica o arquivo original.

Uma máscara identifica pixels diferentes do fundo quase preto. A união das regiões
encontradas define um recorte que remove margens vazias. Escala usa o menor fator
necessário para caber em bounds. `scaled_images` guarda os tamanhos já calculados.

`draw()` retorna o retângulo efetivo da imagem para o inspetor. Falha ao carregar
não derruba o jogo: fica um retângulo de reserva. No diagnóstico, sprite ausente
é tratado como falha de distribuição.

## ui/attack_view.py — AttackView

**Papel:** painel, instruções, sessão de minijogo e leitura de resultado.

`start()` cria a arma por factory; `clear()` descarta a sessão.
`can_cancel` só é verdadeiro antes do disparo e sem resultado.
`can_finish` exige resultado e pelo menos 0,65 s de leitura.

`update()` atualiza o minijogo até ele produzir AttackResult; depois avança o timer
de leitura. O controlador recebe esse resultado e calcula HP/durabilidade.
`draw()` mostra tempo, controles, precisão, dano e bônus e limita o desenho à arena.
`debug_regions()` reúne a região do painel e as regiões expostas pela arma.

## ui/defense_view.py — DefenseView

**Papel:** painel da defesa, sessão atual, instruções e dados do inspetor.

O painel lógico é fixo em (96, 200, 448, 186), com borda e padding.
A implementação atual não muda o tamanho da arena para cada ataque.

`start()` cria DefenseRound com inimigo, padrão anterior e um padrão explícito
opcional de teste. Guarda o padrão escolhido no controlador para evitar repetição.

`draw()` mostra obstáculos, coração e nome durante a introdução; clipping mantém
o desenho dentro do conteúdo. `debug_regions()` produz retângulos para coração,
projéteis e segmentos. A caixa de um segmento no F3 é sua região envolvente;
a colisão diagonal real usa distância até a linha, não a caixa inteira.

## ui/battle_screen.py — BattleScreen

**Papel:** compor a interface única dos três encontros e conectar interação às regras.

O construtor cria layout, fontes, sprite, menu, AttackView, DefenseView, duas TextBox
(menu e ACT), TextInput, InventoryView e efeitos. `act_open` identifica a ação ACT;
`dialogue` seleciona a caixa correspondente.

### Atualização da apresentação

`_refresh_dialogue()` copia controller.dialogue_lines para a caixa, anima resposta
e vitória, inicia minijogo/defesa quando necessário e atualiza foco da digitação.
Criar a sessão só se ela ainda não existe evita reiniciá-la em cada atualização.

`set_input_focus()` controla TEXTINPUT e repetição para editar texto.
`release_controls()` limpa as teclas de arma e coração quando a aplicação pausa.

### Retorno e leitura

`_return_to_menu()` respeita cancelamento da arma e fases obrigatórias.
`_finish_attack_reading()` respeita os 0,65 s antes de delegar o fim do resultado.
`_advance_reading()` primeiro completa/avança a página e só depois cobra a próxima
etapa do ACT. Em erro, o rascunho não é apagado; numa resposta bem-sucedida lida,
ele pode ser limpo.

### Encaminhamento de eventos

`handle_event()` decide o destino pelo BattleState. Durante defesa, envia ao Heart;
em ataque, à arma; digitando, ao TextInput; mochila, à InventoryView; menu, ao ActionMenu.
Confirmar não é propagado indiscriminadamente para todos os componentes.

Isso evita abrir FIGHT e já disparar pelo mesmo Enter, ou apertar Enter no ACT e
ativar outro botão junto. Repetições de Enter/espaço são filtradas.

Os métodos separados são:
`_handle_attack_input`, `_handle_act_input`, `_handle_inventory_input`,
`_handle_mercy_input`, `_handle_action_menu_input` e `_handle_reading_input`.
Eles traduzem a entrada, delegam a decisão e apresentam o resultado.

### Atualização por frame

`update(dt)` avança flashes, arma/defesa, recolhe resposta pronta e anima texto/cursor.

`_update_player_attack()` entrega AttackResult ao controlador. O retorno booleano
de resolve_attack permite tocar som só quando o resultado foi aceito pela primeira vez.

`_update_defense()` atualiza DefenseRound usando `_receive_defense_hit()` como callback.
Esse callback pede ao controlador o dano real e toca feedback. Ao terminar, limpa
a sessão e atualiza o diálogo, respeitando se o controlador marcou derrota.

### Desenho

`_draw_enemy()` mostra sprite e informações do estado, com versão menor nas telas altas.
`_draw_dialogue()` escolhe defesa, arma, mochila ou texto.
`_draw_status()` apresenta vida e barra proporcional limitada a 0–1.
`_text()` reaproveita fonte para um rótulo. `draw()` monta o frame completo e o menu.

“Desenhar não aplica regras” não significa que toda função draw seja matematicamente
pura: há atualização de rótulo, cache de imagem, cor de borda e seleção visual limitada
em alguns componentes. O que fica fora do desenho é aplicar dano, consumir item,
avançar a física ou enviar uma requisição à IA.
