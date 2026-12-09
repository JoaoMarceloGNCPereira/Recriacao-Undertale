# Guia de apresentação e continuidade do projeto

> Limpeza final: consulte [a organização atual](current_architecture.md) para
> o mapa vigente. Este guia mantém as etapas anteriores como registro do progresso.

> Atualização mais recente: defesa com os dez padrões já implementada.
> Consulte [defesa e ataques inimigos](enemy_defense.md) para turnos, controles,
> gravidade, dano e derrota. A suíte passou a 113 testes.

> Codigo reorganizado sem mudar a jogabilidade. Consulte [o mapa da refatoracao](code_map.md) para os novos caminhos e nomes.

> Atualização: os quatro ataques do jogador já funcionam, com dano e vitória
> por combate. O [guia dos ataques](player_attacks.md) detalha a etapa mais
> recente e complementa as seções históricas deste documento.

Este documento descreve o código no fechamento de 9 de dezembro de 2026. Serve para estudar, preparar a demonstração e orientar as próximas etapas. Os nomes do código continuam em inglês; as explicações estão em português.

## 1. Como apresentar a proposta

Uma explicação inicial possível, para adaptar com suas próprias palavras:

> Meu projeto é um protótipo de batalha inspirado em Undertale, desenvolvido em Python com Pygame. A principal diferença é o ACT: o jogador escreve sua própria mensagem, e uma IA responde interpretando o inimigo. O jogo apresenta a resposta com efeito de digitação e páginas. Quando o inimigo aceita parar, o jogador pode escolher MERCY para vencer pacificamente. Também existe uma mochila com poções e armas. O objetivo é construir e entender uma batalha completa, com código separado por responsabilidade e desenvolvimento em etapas.

Não apresente o protótipo como um jogo completo: defesa, sprites finais e outras partes ainda estão planejados. Os quatro ataques do jogador já funcionam. A implementação teve assistência do Codex; vale explicar essa colaboração com transparência e demonstrar seu entendimento do código.

## 2. O que funciona hoje e o que ainda falta

| Parte | Situação atual |
|---|---|
| Execução | Ambiente virtual, dependências declaradas e iniciadores para Windows. |
| Interface | Painel central, status do jogador, quatro botões, teclado e mouse. |
| Tamanho da janela | Redimensionamento proporcional, com conversão correta dos cliques. |
| Texto | Quebra de linhas, páginas, setas e digitação progressiva. |
| ACT | Entrada gráfica, chamada real ao Gemini, espera sem bloquear e resposta no painel. |
| MERCY | Verde-água quando disponível, confirmação e vitória pacífica. |
| Mochila | Lista paginada, quantidade, durabilidade, uso de poções e equipamento. |
| FIGHT | Quatro minijogos, dano por precisão, desgaste e vitória por combate. |
| Defesa | Bullet hell ainda não implementado. |
| Arte | O retângulo escrito SPRITE é temporário. As referências não são sprites finais integrados. |
| Outros inimigos | Sapo, cavaleiro e esqueleto mago selecionáveis, usando a mesma tela de batalha. |
| Início e opções | Título provisório, jogar, seleção de inimigo, dois volumes e tamanho da janela. |
| Executável | Caminhos preparados; ainda não há build validado em uma máquina sem Python. |
| Salvamento e lobby | Não implementados. Dados da partida ficam em memória. |
| Inspetor visual | F3 mostra limites e atributos dos componentes sob o mouse, sem edição. |
| Feedback de ação | Flash curto, efeitos 8-bit locais e bip de aviso gerado pelo mixer. |
| Música de fundo | MP3s fornecidos em `soundtrack/`, com temas mapeados por menu/inimigo. |

## 3. O que foi feito até aqui

### 3.1. Recuperação do projeto

O projeto tinha problemas de ambiente e chamadas incompatíveis entre classes. Foram corrigidos os argumentos do fluxo ACT, a criação dos inimigos com HP, o retorno da IA quando já convencida e o uso do HP informado ao jogador. Também foi corrigido o caminho da fonte e removida uma dependência externa usada apenas para nomes de cores.

Exemplos de itens em `models/items.py` eram executados durante a importação e imprimiam informações sem o jogador pedir. Esse código de demonstração foi retirado do caminho de importação. A mochila também deixou de usar uma lista mutável como argumento padrão, que poderia fazer instâncias compartilharem itens sem intenção.

### 3.2. Execução mais fácil em outra máquina

`requirements.txt` declara `pygame-ce`, `google-genai` e `python-dotenv`. Usamos pygame-ce com `import pygame`; localmente, a aplicação foi executada com Python 3.14.1. O projeto está configurado para Python 3.12, 3.13 e 3.14.

`run.bat` chama `scripts/run.ps1`, que cria `.venv` quando necessário, verifica a versão do Python, instala os requisitos e inicia o jogo. `test_act.bat` usa o mesmo ambiente para a conversa de terminal. Isso evita executar sem querer no Python global, que pode estar sem bibliotecas instaladas.

`.env.example` mostra os nomes das configurações sem incluir uma chave real. O `.env` fica fora do Git. A chave é lida como `GEMINI_API_KEY`; `GEMINI_MODEL` permite trocar o modelo sem editar o código. O padrão atual é `gemini-3.5-flash-lite`: o modelo usado anteriormente foi recusado pela API durante um teste.

`app_paths.py` localiza a configuração na pasta do projeto durante o desenvolvimento e, futuramente, ao lado do executável. Fontes e imagens internas são procuradas relativamente ao módulo, conforme o funcionamento do PyInstaller. Preparar caminhos não substitui testar o executável final.

### 3.3. Interface modular

A bola branca de teste saiu do loop atual. Em seu lugar, a tela passou a reunir região do inimigo, painel de texto, HP e menu alinhado. `Panel` representa uma região com retângulo, borda e padding. O painel do menu distribui quatro botões igualmente, sem precisar desenhar uma borda ao redor do conjunto.

Cada botão usa o mesmo retângulo para desenho e clique. O menu guarda um índice selecionado; teclado e mouse alteram esse mesmo índice. Amarelo representa seleção, o coração vermelho indica foco e verde-água comunica que MERCY está disponível.

### 3.4. Texto, entrada e IA

`TextBox` mede as palavras, quebra as linhas e agrupa essas linhas em páginas. O texto tem tamanho fixo; não encolhe conforme a resposta cresce. Enter primeiro revela a página inteira e depois avança. A seta esquerda permite reler uma página anterior.

O espaçamento entre palavras recebeu três pixels lógicos extras. `measure_text()` e `draw_spaced_text()` usam a mesma regra, para a medida da linha corresponder ao desenho.

`TextInput` implementa a barra do ACT com uma string, Backspace e Enter. `ActConversation` faz a requisição em uma thread e entrega o resultado por uma fila. O inimigo existe desde o início da batalha para compartilhar HP com FIGHT; o cliente de IA é criado no primeiro acesso à conversa e reutilizado, preservando o histórico.

### 3.5. MERCY e mochila

O resultado do ACT já libera MERCY. O jogador precisa selecionar e confirmar que quer poupar; só então o estado muda para vitória. Uma aceitação já conquistada não desaparece por um erro de rede posterior.

As classes originais `Item`, `Potion`, `Weapon`, `Backpack` e `ItemFactory` foram reaproveitadas. Seus métodos de criação continuam sendo usados em `battle/setup.py`, que monta uma mochila de demonstração. A vida exibida passou a vir do objeto `Player`, evitando outra cópia de HP no controlador.

## 4. Como explicar a organização do código

| Arquivo ou pasta | Responsabilidade |
|---|---|
| `Main.py` | Argumentos de tamanho, inicialização e encerramento do Pygame. |
| `game.py` | Loop de eventos, atualização e desenho. |
| `debug/inspector.py` | Lista das regiões visíveis, destaque das caixas e tooltip de atributos. |
| `audio/sound_effects.py` | Carrega efeitos 8-bit e mantém bipes de reserva. |
| `audio/music.py` | Toca a faixa de fundo e evita reiniciá-la a cada frame. |
| `ui/layout.py` | Posições e tamanhos lógicos. |
| `ui/viewport.py` | Escala da janela e conversão do mouse. |
| `ui/panel.py`, `button.py`, `menu.py` | Regiões, aparência e seleção dos botões. |
| `ui/theme.py` | Cores, cache de fontes e espaçamento de palavras. |
| `ui/text_box.py`, `text_input.py` | Apresentação e entrada de texto. |
| `ui/inventory_view.py` | Lista da mochila, páginas e seleção. |
| `ui/battle_screen.py` | Composição visual e encaminhamento dos eventos. |
| `battle/controller.py` | Estados e regras atuais da batalha. |
| `battle/act_conversation.py` | Requisição em background e fila de respostas. |
| `battle/setup.py` | Conteúdo inicial da mochila. |
| `models/entities.py`, `models/items.py` | Entidades e itens existentes, com os acréscimos necessários. |
| `ai/enemy_chat.py` | Configuração do Gemini, conversa e processamento do score. |
| `tests/` | Verificações automáticas e teste manual com API real. |

`legacy/Buttons.py`, `legacy/Renderer.py` e `legacy/BattleSystem.py` são protótipos antigos. Não são os responsáveis pelo fluxo gráfico atual. Comece a explicação por `Main.py` e `game.py`, seguindo os imports reais, para não apresentar a implementação antiga por engano.

Modularizar significa separar responsabilidades. Um exemplo: a mochila armazena objetos; `InventoryView` desenha esses objetos e devolve o índice confirmado; o controlador decide o efeito de usar aquele objeto. Não precisamos transformar cada operação pequena em uma nova classe.

## 5. Conceitos que você deve conseguir explicar

### Loop e tempo entre frames

Em cada repetição, o jogo recebe eventos, atualiza o que mudou com o tempo e redesenha. `clock.tick(60)` limita a frequência e informa o tempo decorrido em milissegundos. Dividimos por 1000 para obter `dt` em segundos.

A digitação progressiva faz, conceitualmente:

```python
visible_characters += characters_per_second * dt
```

O contador é limitado ao tamanho da página. Desenhamos apenas `page_text[:int(visible_characters)]`. Assim, a velocidade depende do tempo e não de um número fixo de letras por frame. Não usamos `sleep()` para esperar as letras aparecerem.

### Coordenadas lógicas e coordenadas da janela

O desenho usa 640×480. A janela normalmente começa em 960×720 e pode mudar. A escala é o menor valor entre largura disponível / 640 e altura disponível / 480. A imagem é centralizada; sobra espaço preto quando as proporções são diferentes.

Para verificar um clique, descontamos a posição dessas faixas e desfazemos a escala. Em uma janela 1280×720, a área do jogo mede 960×720 e começa em x=160. O centro da janela, (640, 360), corresponde a (320, 240) no jogo. Cliques nas faixas externas são ignorados.

Isso é adaptação por escala, sem reorganizar o conteúdo como media queries de uma página web. Em janelas muito pequenas, as letras também ficam pequenas. Escalas inteiras preservam pixels mais uniformes.

### Entrada de texto, como na calculadora

O princípio do exemplo da calculadora foi mantido: ler eventos e seguir desenhando. `TEXTINPUT` acrescenta `event.text`, incluindo espaços e acentos. `KEYDOWN` identifica comandos: Backspace aplica `text[:-1]` e Enter devolve a mensagem para envio.

Usar `TEXTINPUT` evita misturar caracteres com comandos do menu. Enquanto a barra está ativa, A, D e espaço são texto. O campo tem limite de 300 caracteres, edita no final e mostra o trecho final quando a mensagem fica maior que sua largura.

### Thread e fila

Uma chamada de rede pode demorar. Se ela fosse executada diretamente no loop gráfico, a janela pararia de atualizar durante a espera.

O fluxo atual é: mensagem → thread da requisição → fila de resultados → controlador → painel. A thread cuida da rede e não desenha. O loop consulta a fila com `get_nowait()`, que devolve imediatamente se não houver resultado. A variável `busy` impede duas chamadas simultâneas.

Sair do ACT não cancela a chamada. A resposta fica guardada e não tira o jogador de outro menu. Falhas são apresentadas como texto, e a mensagem enviada é preservada para uma nova tentativa. Threads daemon não mantêm o processo aberto após fechar a aplicação.

### Estados e foco da entrada

| Estado | O que recebe os comandos |
|---|---|
| `PLAYER_MENU` | Seleção de FIGHT, ACT, ITEM ou MERCY. |
| `PLAYER_ATTACK` | Minijogo da arma recebendo entrada e atualizando movimento. |
| `ATTACK_RESULT` | Dano aplicado; animação congelada e resultado para leitura. |
| `ACT_INPUT` | Digitação e envio. |
| `ACT_WAITING` | Aguarda; permite voltar, bloqueia outro envio. |
| `ACT_RESPONSE` | Leitura e páginas; ao terminar, volta a digitar. |
| `ITEM_MENU` | Seleção, páginas e confirmação de item. |
| `MERCY_MENU` | Confirmação de poupar, se disponível. |
| `VICTORY` | Resultado terminal da batalha. |

Os estados evitam interpretar uma tecla como digitação e ação de menu ao mesmo tempo. A vitória não pode ser desfeita pelo Esc nem por uma resposta atrasada da API.

### O que a IA realmente faz

O prompt fornece nome, personalidade, objetivo da conversa e HP do inimigo. A resposta deve começar com `[SCORE: X]`. O código usa expressão regular para extrair esse número, limita-o a 0–100 e remove a tag do diálogo visível.

Cada inimigo tem um limite: Froggit 30, esqueleto 85 e cavaleiro 70. Ao atingir o limite, `is_convinced` fica verdadeiro. Isso libera MERCY; a escolha e a confirmação continuam sendo regras do jogo. O esqueleto é um arquimago que já reinou sobre o mundo. É resistente a argumentos fracos, mas tem um fraco por boas piadas: fazer o próprio esqueleto rir várias vezes é um caminho alternativo à paz. O prompt orienta somar cerca de 20–30 pontos por piada nova bem-sucedida, sem exigir também argumentos políticos. Não basta o jogador dizer que riu ou repetir uma piada. Essa é uma orientação ao modelo, não uma contagem determinística de risadas implementada no código.

O score não é uma medida científica nem uma probabilidade calibrada: é uma avaliação gerada pelo modelo. A IA pode produzir respostas diferentes e não há garantia de que todo prompt será seguido. Atualmente uma resposta sem tag ainda pode ser exibida, mantendo o score anterior. Não confunda a IA do diálogo com o futuro sistema de ataques: ela não controla projéteis nem altera diretamente o HP do jogador.

### Herança, quantidade e equipamento

`Potion` e `Weapon` herdam os atributos comuns de `Item`. `Backpack` contém uma lista desses objetos. Uma poção usa quantidade para representar unidades iguais; uma arma mantém sua durabilidade individual.

Foram acrescentados `quantity`, `durability_ratio`, `weapon_type` e a referência `equipped_weapon`. Equipar aponta para o objeto já existente, mantendo-o na lista. Confirmar a mesma arma a desequipa. Remover uma arma equipada limpa essa referência.

Usar uma poção consome uma unidade e aplica seus campos existentes: cura, força e defesa. A cura não ultrapassa `max_hp`; se a poção não tiver efeito naquele momento, não é consumida. Quando a quantidade chega a zero, a entrada é removida. Armas com durabilidade zero não são equipáveis.

Sem arma válida, `attack_type` retorna `sword`. Isso prepara a futura animação padrão; ainda não existe um golpe sendo executado. Bônus de força e defesa são armazenados no `Player`, mas o combate ainda precisará usá-los.

## 6. Roteiro sugerido para a demonstração

1. Abra pelo `run.bat`. Explique ambiente virtual e dependências em uma frase.
2. Mostre a seleção dos botões com teclado e mouse. Redimensione a janela e confira os cliques.
3. Entre em ITEM. Mostre as três páginas, quantidade e durabilidade. Ligue F3 e passe sobre uma poção para mostrar os campos reais do objeto; desligue F3 para continuar usando o jogo.
4. Equipe o arco e observe `EQ`. Confirme novamente para desequipar. Mostre que a arma continua na mochila.
5. Use uma poção de força ou defesa e observe quantidade e bônus. A vida começa cheia: a poção de cura é preservada, pois não teria efeito.
6. Abra FIGHT e compare os quatro minijogos, a precisão, o dano e o desgaste. O arco usa teclado; o cajado premia alvos diferentes. Consulte `player_attacks.md` para o roteiro detalhado.
7. Abra MERCY antes do convencimento para mostrar que a regra bloqueia poupar.
8. No ACT, escreva uma mensagem de paz. Mostre o indicador de espera e a resposta aparecendo. Avance as páginas.
9. Quando o inimigo aceitar, volte e mostre MERCY verde. Abra e confirme para finalizar pacificamente.

A IA pode não aceitar a primeira mensagem. Continue a conversa e explique que o resultado é variável. Depois da vitória, Esc ou botão direito volta à seleção para experimentar outro inimigo. Dentro de uma ação, o primeiro retorno leva ao menu de ações e o segundo sai da batalha.

Antes da apresentação, confira instalação, conexão e chave. Tenha capturas de uma conversa real para mostrar se a rede estiver indisponível; identifique-as como capturas. Os testes com inimigo falso verificam o programa, mas não devem ser apresentados como conversa real com a IA.

## 7. Perguntas prováveis e respostas curtas

**Por que Python e Pygame?** Python facilita acompanhar o código; Pygame fornece janela, eventos, superfícies, fontes e desenho, deixando as regras sob nosso controle.

**Precisa do Python 3.12?** O projeto está configurado para 3.12–3.14 e foi executado localmente em 3.14.1 usando pygame-ce. A matriz do GitHub Actions verifica essas versões em Linux; isso não prova compatibilidade de toda máquina ou de um executável futuro.

**Por que apareceu erro de dotenv antes?** A biblioteca estava na `.venv`, mas a execução usava outro interpretador. Dependências são instaladas por ambiente. Os iniciadores usam explicitamente o Python do projeto.

**Por que a tela não trava?** A rede roda em uma thread. O loop continua processando eventos e desenhando; a fila devolve o resultado quando ele chega.

**Por que páginas e não fonte cada vez menor?** Mantêm a legibilidade de respostas longas e são simples de controlar com teclado. O mesmo componente serve para qualquer diálogo.

**Como a IA lembra da conversa?** Reutilizamos o mesmo objeto de chat do SDK durante a execução. Isso não é um banco de dados nem um salvamento permanente da partida.

**A chave vai dentro do executável?** Não deve ir. A configuração fica externa. A conversa real continua exigindo internet e acesso ao modelo, mesmo com um executável.

**Como evitar poções infinitas?** O consumo reduz `quantity`; em zero, remove o objeto da lista. Usar um item fora de ITEM é bloqueado pelo controlador.

**Por que poção tem durabilidade?** Mantivemos a estrutura comum que já existia. Nesta etapa o uso gasta quantidade; não aplicamos desgaste automático à pilha restante.

**O que ainda é provisório?** Arte, defesa, recompensas e persistência. FIGHT já funciona; os valores de dificuldade e dano são iniciais. A mochila de demonstração reinicia a cada encontro novo.

**Como foram feitos os testes?** A suíte atual tem 101 testes automatizados e um smoke test gráfico. Usa tela virtual e respostas controladas para testar sem rede; o áudio é verificado com um dispositivo virtual. Chamadas reais ao Gemini com os três inimigos foram feitas em etapas anteriores. Nesta etapa, o ACT foi verificado sem rede, incluindo o envio do HP atual.

**O modo dev altera os dados?** Não existe edição de atributos. Ele lê retângulos e valores e desenha uma camada por cima. Durante a inspeção, os cliques e teclas de ação ficam bloqueados. O loop continua atualizando animações e eventuais respostas de IA, por isso valores ainda podem mudar pelo funcionamento normal do jogo.

## 8. Próximas etapas, em ordem

### Etapa 1 — Regras do combate e ataque com espada (concluída)

Espada, precisão, dano, bônus de força, desgaste e vitória por combate foram implementados. Sem arma válida, usamos a espada padrão. As ações que gastam turno serão definidas ao integrar a defesa.

Os testes cobrem acerto bom, erro, arma quebrada, ausência de arma e aplicação de dano uma única vez. A IA não participa desse cálculo.

### Etapa 2 — Defesa mínima em bullet hell

Criar uma arena delimitada no painel central, um coração controlável e um único padrão de projéteis. Limitar movimento à arena, detectar colisões e aplicar dano. Acrescentar invulnerabilidade breve após um acerto para não perder HP a cada frame da mesma colisão.

Concluir quando a fase tiver duração definida e terminar em retorno ao menu ou derrota do jogador. Usar `dt` para movimento, para evitar velocidade diferente conforme a máquina.

### Etapa 3 — Fechar uma batalha completa

Conectar ação do jogador, resolução e ataque do inimigo. Definir se conversar, usar poção e equipar consomem turno. Aplicar os bônus de defesa ao dano recebido e os de força ao ataque. Implementar derrota, reinício e limpeza dos dados do encontro.

Concluir quando uma batalha puder terminar por dano, misericórdia ou derrota do jogador. Tratar requisições antigas da IA para que não afetem um encontro novo.

### Etapa 4 — Arte e identidade do inimigo

Preparar as imagens escolhidas, retirar elementos de interface presentes nas referências e verificar recorte, transparência e legibilidade. Substituir o marcador SPRITE e usar escala que preserve pixel art. Confirmar a origem e as condições de uso das imagens antes de uma distribuição pública.

Começar com Froggit completo. Depois permitir selecionar cavaleiro e esqueleto mago, passando os dados corretos de nome, HP, personalidade e imagem ao controlador, sem deixar o nome Froggit fixo na interface.

### Etapa 5 — Outras armas (concluída) e padrões inimigos

Arco usa mira pelo teclado com oscilação suave; machado exige antecipar o alvo vertical; cajado dispara três projéteis em cinco alvos horizontais. Detalhes e parâmetros estão em `player_attacks.md`.

Cada minijogo devolve `AttackResult`, e o controlador calcula o dano. O cajado recebe bônus ao acertar alvos diferentes na mesma rajada. Padrões de ataque dos inimigos permanecem futuros.

### Etapa 6 — Inimigos, rendição e equilíbrio

Adicionar um padrão próprio por inimigo: sapo, cavaleiro e esqueleto mago. Reutilizar movimento e colisão dos projéteis. Depois aumentar a variedade se houver tempo.

Definir a rendição por força ou pouca vida, separadamente do convencimento por conversa. Ambos poderão liberar MERCY. Ajustar dificuldade, durabilidade, efeitos das poções e extensão das respostas. Inventário não deve ganhar um sistema complexo de comércio ou raridade sem necessidade para o trabalho.

### Etapa 7 — Apresentação e distribuição

Revisar fontes, instruções, feedback de dano e transições. Ensaiar a demonstração e atualizar este guia com o comportamento final. Manter os testes automáticos e verificar uma instalação limpa.

Gerar o executável com PyInstaller no sistema de destino, incluindo a fonte e as imagens. Testar em outra máquina sem Python instalado, com e sem configuração da IA. Avaliar console versus janela gráfica e tratar erros de inicialização de forma visível. Não prometer que gerar um único arquivo encerra os testes de compatibilidade.

### Extra — Lobby simples

Somente depois da batalha completa e estável, criar um ambiente pequeno para movimentar o personagem e escolher o inimigo. O lobby inicia o encontro e recebe seu resultado. Exploração extensa, missões e mundo aberto estão fora da prioridade deste trabalho.

## 9. Como estudar e retomar o projeto

Leia nesta ordem: `Main.py` → `game.py` → `battle/controller.py` → `ui/battle_screen.py`. Depois siga uma funcionalidade inteira: por exemplo, digitar em `TextInput`, enviar em `ActConversation` e apresentar em `TextBox`. Para itens, acompanhe `ItemFactory` → `Backpack.items` → `InventoryView` → `use_inventory_item()`.

Treine explicar o caminho de um evento, o motivo de cada estado e onde está a única fonte de HP do jogador. Experimente mudar uma constante visual e prever o resultado antes de executar. Não é necessário decorar cada linha; é necessário entender as responsabilidades e conseguir localizar a regra perguntada.

Comandos para verificar o projeto:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
.\.venv\Scripts\python.exe tests\smoke_test.py
```

O teste manual `tests/check_live_act.py` usa a API real e sua cota; não é parte da suíte automática. Os testes locais passaram no fechamento documentado. O workflow está configurado para repetir verificações no GitHub, mas o status de uma execução remota deve ser conferido no próprio serviço.

Ao retomar, o próximo objetivo é uma espada funcionando contra Froggit. Manteremos a regra de evolução: um incremento pequeno, explicação do que mudou, verificação e uma versão utilizável antes de acrescentar a próxima mecânica.

## 10. Extra de apresentação: inspetor visual

F3 liga e desliga o inspetor. Escolhemos uma tecla de função para não retirar caracteres da barra do ACT. O arquivo separado `debug/inspector.py` não é um framework de dev tools: contém uma lista de regiões e funções curtas para localizar e destacar o que está sob o mouse.

Cada região tem nome, retângulo e atributos. `collect()` lê esses dados da tela atual. `find_at()` testa se o ponto do mouse está dentro de cada retângulo. Se um item está dentro de um painel, ambos recebem borda azul; a menor caixa recebe amarelo e tem suas informações exibidas. Entre os botões, dá para selecionar visualmente o painel invisível que organiza o menu.

A caixa de atributos tem uma linha por campo e tenta ficar fora do elemento. Se um texto for longo, ele é abreviado na visualização. O valor original permanece intacto. Os números da geometria são da tela lógica, então vale demonstrar que continuam iguais mesmo com a janela ampliada.

Exemplo de fala durante a demonstração:

> Aqui aparece um objeto Potion, que herda de Item. Quantidade, durabilidade e efeitos são valores desse objeto, e não textos inventados para a tela. A borda externa mostra o painel que contém a lista. Quando desligo o inspetor, os mesmos objetos voltam a responder aos comandos normais do jogo.

O modo dev bloqueia o encaminhamento de eventos para as ações, mas não pausa animações nem chamadas já iniciadas. Ele não envia outra mensagem ao Gemini, não usa itens e não equipa armas. Os testes verificam isso, a conversão do mouse após redimensionar, as bordas de regiões aninhadas, a seleção apenas dos itens da página visível e a caixa de informações perto das bordas da tela.

## 11. Feedback visual e sonoro

Confirmar um botão provoca um flash azul-claro de 0,18 segundo. Nas linhas da mochila, o flash verde indica que o item foi usado/equipado, e o vermelho que a ação não estava disponível. O resultado também aparece por escrito. A última poção some normalmente, sem fazer outro item piscar no lugar dela.

O código guarda `flash_time` e subtrai `dt` a cada atualização. A cor temporária é usada somente enquanto o contador é positivo. É o mesmo princípio do efeito de digitação: o loop continua funcionando, sem `sleep()`. O F3 pode mostrar esse contador diminuindo.

O Pygame possui seu próprio módulo de áudio, `pygame.mixer`. Inicialmente criamos três bipes com `Sound(buffer=...)`. Depois, confirmação e sucesso foram substituídos pelos efeitos 8-bit de Fupi, disponíveis como CC0. O aviso e os sons de reserva continuam sendo gerados pelo código. Não foi necessário instalar bibliotecas extras.

Uma amostra de áudio é um número que representa a amplitude da onda em um instante. `math.sin()` produz a onda; a frequência muda o tom e a quantidade de amostras define a duração. `array('h')` armazena números inteiros de 16 bits. A intensidade diminui nas extremidades para evitar um estalo ao começar ou terminar o bip.

Não é necessário decorar a fórmula da onda para explicar a arquitetura: os sons são preparados uma vez em `SoundEffects` e depois só chamamos `play("success")`, por exemplo. O próprio mixer cuida da reprodução em background. Não precisamos criar outra thread para áudio.

O controlador informa se o uso de um item realmente funcionou com `item_action_succeeded`. A tela usa essa informação para escolher a cor e o som. Uma poção de cura com vida cheia gera aviso e não é consumida. Sem dispositivo de áudio, o jogo mantém todo o feedback visual.

Para demonstrar, use uma poção de força ou defesa: a quantidade diminui, a linha pisca e toca um bip. Depois tente curar com a vida cheia: ela é preservada e o aviso é diferente. O volume é ajustável em `SoundEffects.VOLUME`. Os testes validam áudio virtual; o volume percebido deve ser conferido no computador da apresentação.

Fonte técnica: [documentação oficial do mixer do pygame-ce](https://pyga.me/docs/ref/mixer.html).

## 12. Música ambiente e efeitos 8-bit

As quatro músicas fornecidas ficam em `soundtrack/`. Título, configurações e seleção usam 01. Cada batalha mantém o tema do inimigo em loop: 06 para sapo, 59 para cavaleiro e 46 para esqueleto. Alternar entre ações não muda nem reinicia a faixa; nem mesmo a vitória troca o tema antes de sair do encontro.

`MusicPlayer` procura o MP3 pelo número e usa `pygame.mixer.music.load()` e `play(loops=-1, fade_ms=250)`. O `current_theme` evita reiniciar a música a cada atualização. A entrada suave ocorre em background. Não usamos uma espera nem criamos outra thread para tocar música.

A diferença importante para explicar é: `Sound` mantém efeitos curtos em memória; `music` reproduz uma faixa por streaming. O canal de música é separado dos efeitos, permitindo ouvir ambos ao mesmo tempo. O volume do fundo é 0.25 e o dos efeitos é 0.45, ajustáveis por constantes.

O clique é `8bit Menu Highlight` e o sucesso é `8bit Menu Select`, ambos de Fupi. A página do autor os publica como CC0; a origem e os links estão em `assets/audio/CREDITS.md`. Essa licença se refere aos efeitos, não às músicas de Toby Fox fornecidas para o projeto.

Para demonstrar, abra o jogo e escute a faixa 01, escolha um inimigo e observe a mudança. Alterne entre ACT, ITEM e FIGHT e mostre que a música continua. A faixa 01 só retorna ao sair da batalha. No executável futuro, as pastas de música e efeitos deverão ser incluídas como recursos, assim como a fonte.

## 13. Menu inicial, opções e encontros compartilhados

O fluxo agora é título → Jogar → escolha do inimigo → batalha. O título ainda é provisório, definido por `GAME_TITLE` em `config.py`. As mesmas classes de botão são usadas nos menus novos. A escolha por botões substitui temporariamente o lobby explorável, que continua sendo uma tarefa extra.

`GameApp.scene` controla as telas gerais (`title`, `settings`, `enemies`, `battle`). `BattleState` continua controlando somente o que acontece dentro da batalha. Essa separação resolve a música: o tema depende da cena e do inimigo, não de cada ação individual do jogador.

Configurações contém volume da música, volume dos efeitos e tamanho da janela. Volumes mudam em passos de 5%, limitados a 0–100%. O tamanho percorre opções que cabem no monitor. Mouse e teclado funcionam; as alterações são imediatas e ficam em memória durante a execução, inclusive ao trocar de inimigo. Não há persistência em arquivo nesta etapa.

`battle/enemies.py` é um dicionário com as três fábricas existentes: `Frog`, `Knight` e `Skeleton`. Cada classe informa seu nome em `NAME`. O controlador escolhido passa a fábrica ao chat, e a mesma `BattleScreen` lê nome e dados do controlador. Não criamos três telas diferentes. O esqueleto recebeu a personalidade de mago prevista na proposta; os ataques próprios continuam futuros.

Ao escolher outro inimigo, `start_battle()` cria controlador, mochila, vida e conversa novos. O objeto de efeitos sonoros e o controle de música são reaproveitados, preservando os volumes ajustados. Uma resposta pendente do encontro antigo não pode atualizar a tela nova porque pertence à fila do controlador anterior.

Esc ou botão direito sai de uma ação para o menu de batalha. No menu de batalha, retorna à escolha de inimigos. Na vitória, também retorna à escolha, sem reabrir o encontro encerrado. Para mostrar a interface, comece agora pelo título, teste uma configuração, escolha um inimigo e depois siga o roteiro anterior.

Além dos testes automáticos, foram enviadas mensagens reais aos três perfis pela interface compartilhada. Froggit respondeu de modo tímido, o cavaleiro defendeu sua honra e o esqueleto respondeu com piada e magia. O score variou, como esperado; a validação foi do fluxo e da personalidade, não de uma frase fixa.
