# 9. O que cada arquivo de teste verifica

## Como os testes funcionam

Há 16 arquivos test_*.py com 130 métodos de teste, além de seis scripts de verificação.
Eles não fazem parte do loop normal do aplicativo.

unittest descobre classes derivadas de TestCase e executa métodos test_*.
setUp prepara um caso novo; tearDown limpa o caso. setUpClass/tearDownClass preparam
e encerram recursos compartilhados da classe, como pygame.init()/quit().

assertEqual compara valores; assertIs verifica identidade; assertTrue/False verificam
condições; assertRaises verifica erros esperados. Um teste passar significa que suas
condições observadas foram satisfeitas, não que todo o programa foi formalmente provado.

Os testes gráficos usam drivers SDL dummy para criar superfícies e tocar áudio sem
precisar de monitor/alto-falante reais. Injetam eventos do Pygame para simular interação.

Mocks e fakes substituem rede ou outras partes externas de propósito. Isso permite
repetir um teste sem cota, internet ou respostas variáveis. Não substitui a verificação
real da integração, feita por outro script.

## tests/test_act_flow.py — 10 testes

Exercita a conversa pela interface: acentos, espaço, Backspace, envio vazio,
limite de 300 caracteres, uma requisição por vez, leitura e retorno, rascunho,
resposta atrasada, erro e liberação de MERCY.

FakeEnemy guarda mensagens e usa threading.Event para controlar quando a resposta
é liberada. O jogo usa sua ActConversation real, com esse inimigo injetado.
join aparece na coordenação do teste, não como espera bloqueante no loop do jogo.

Também verifica que erro posterior não retira uma aceitação e que resposta atrasada
não reabre uma batalha vencida.

## tests/test_ai_chat.py — 2 testes

Testa o processamento real de texto e SCORE sem criar um cliente externo.
Usa __new__ para construir a instância sem executar o __init__ que inicializaria
a API, e fornece uma resposta controlada.

Verifica remoção da tag, limite de score 150 para 100, aceitação e rejeição de
resposta vazia. Não mede a inteligência, a personalidade nem a qualidade do serviço.

## tests/test_app_paths.py — 5 testes

Confere configuração no projeto, ao lado do executável, fora do .app e em
executável de terminal do Mac. Verifica também fonte independente da pasta atual.

patch simula atributos de sys e diretórios temporários. Esses casos explicam a
regra de caminho; sozinhos não equivalem a rodar o jogo em um Mac real.
A distribuição também foi verificada nos runners nativos.

## tests/test_completion.py — 3 testes

Confere MERCY por força no sapo e nos gêmeos, resistência do arquimago, impossibilidade
de poupar inimigo morto e ausência de cobrança duplicada ao reler ACT.
Protege as condições de término e gasto de turno.

## tests/test_debug_inspector.py — 10 testes

Confere alternância por F3, ignorar repetição, alvo menor em regiões sobrepostas,
painel invisível, inspeção sem selecionar/consumir item, página visível da mochila,
suspensão da digitação, transformação do mouse, posição de tooltip e fechamento.

A condição importante é que inspecionar não execute uma ação normal da UI.

## tests/test_defense_adjustments.py — 5 testes

Confere que espada fincada atravessa o trajeto e para, que energia distante acelera
mais sem ultrapassar a velocidade desejada limite e que o corredor usa a velocidade
ajustada. Testa também os dez atalhos F3 com clique ampliado e restauração de HP,
e que esses botões não funcionam fora do modo apropriado.

## tests/test_enemy_defense.py — 13 testes

Percorre os dez padrões, término e limites de objetos. Usa sementes para reprodução
e verifica escolha sem repetição imediata.

Inclui gravidade só no salto do sapo, salto condicionado ao chão, movimento diagonal,
limites, colisão por segmento, avisos sem dano, ondas com pelo menos dois feixes,
língua travada, espadas persistentes, quinze tiros do cajado inimigo, quarta esfera,
rastro, invulnerabilidade, derrota e pausa por inspeção.

Esse conjunto verifica tanto geometria quanto integração de turnos e tela.

## tests/test_enemy_sprites.py — 3 testes

Verifica que as imagens reais carregam e cabem em dois tamanhos sem distorção,
que existe fallback se faltarem e que os gêmeos usam um único objeto Knight,
compartilhado com o ACT, sem iniciar cliente de IA só por abrir o encontro.

## tests/test_feedback.py — 8 testes

Verifica flash e som de sucesso/erro, consumo uma vez, desaparecimento da última
poção sem destacar o próximo item, retorno da cor MERCY e ausência de sons de ação
só por inspecionar. Também testa duração/dados de áudio e execução silenciosa em
caso de dispositivo ou formato indisponível.

## tests/test_flavor_text.py — 3 testes

Verifica que reler não muda as frases, que eventos evitam repetição imediata,
que contatos e defesas perfeitas atualizam a sequência e que instruções de MERCY
têm prioridade sobre reações de combate.

## tests/test_front_menu.py — 9 testes

Confere caminho título -> seleção -> batalha, criação dos três inimigos,
música preservada entre ações, encontro novo com dados novos, volumes e tamanhos,
mouse ampliado, inspeção em menus e comandos independentes da ordem dos botões.

O teste de reordenar opções demonstra por que MenuCommand é melhor do que uma
cadeia de regras baseada apenas em índices.

## tests/test_interface.py — 8 testes

Confere alinhamento/espaçamento dos botões, conversão física/lógica do mouse,
navegação circular, confirmar/voltar, clique na posição desenhada, faixas ignoradas,
redimensionamento, fechamento e leitura por páginas.

Verifica apresentação e roteamento de entrada, sem pedir uma resposta real ao Gemini.

## tests/test_inventory_mercy.py — 14 testes

Confere fábricas originais, cura limitada, não gastar cura sem efeito, poção especial,
equipar/trocar/desequipar mantendo os objetos, arma quebrada, item genérico, remoção
da arma equipada e proibição de uso fora da mochila.

Os casos de tela incluem páginas, clique com escala, último item, mochila vazia,
nomes longos e confirmação obrigatória de MERCY com bloqueio após vitória.

## tests/test_music.py — 8 testes

Carrega as quatro faixas, verifica loop sem recarregar tema igual, preservação entre
ações, sobreposição com efeito, falhas sem travamento, cache de tema inválido,
fallback de tema desconhecido e bipes quando não há WAV.

Usar áudio dummy permite conferir decodificação/reprodução no mixer, mas não comprova
volume audível ou qualidade no alto-falante de toda máquina.

## tests/test_player_attacks.py — 22 testes

Verifica fórmula de precisão/dano, centro e borda, timeout, pontuação da mira visível
do arco, movimento aleatório limitado, chegada do machado e equivalência entre passos.

Inclui cinco alvos/três tiros do cajado, alvos distintos, erro inferior seguido de
acerto superior e liberação de teclas. Casos das regras garantem vida compartilhada
com ACT, dano/desgaste uma vez, cancelamento, golpe letal e fotografia de HP.

Casos de UI verificam que abrir FIGHT não dispara, repetição não confirma duas vezes,
há atraso de resultado, voo não é cancelável, pausa por foco/F3, arco usa teclado,
bônus não conta alvo repetido e clipping é restaurado nas quatro armas.

## tests/test_text_box.py — 7 testes

Verifica texto longo sem perda das palavras normalizadas, palavra gigante dividida
sem perder letras, quebras de linha e vazio, velocidade por tempo, completar/avançar,
releitura, restauração de clipping e medição com espaçamento extra.

## tests/smoke_test.py

Verificação curta de integração: importa módulos, inicia Pygame, cria a batalha,
desenha, envia confirmação/volta, atualiza e encerra. Detecta quebra de inicialização,
import ou primeiro frame. Não substitui os 130 casos.

## tests/check_live_act.py

Verificação manual com Gemini real, por eventos da própria UI.
Aceita mensagem, inimigo e captura opcional. Aguarda até 45 s, mantendo frames
sendo desenhados, e imprime score/resposta.

`app.update(60)` completa a animação do texto usando dt grande: não dorme por um minuto.
Esse script acessa rede e cota. Não roda automaticamente com unittest discover.

## tests/check_enemy_sprites.py

Gera três PNGs dos inimigos na tela de batalha, sem API, em artifacts/previews.
É evidência visual para observar proporção e recorte; não é teste de personalidade.

## tests/check_enemy_defense.py

Cria cada padrão com semente 12, avança frames e salva dez capturas e uma do seletor.
MagicBeams é capturado antes para mostrar um momento útil. Não promete balanceamento
apenas porque a imagem ficou bonita.

## tests/check_player_attacks.py

Monta o encontro, equipa cada arma, avança o minijogo e salva quatro capturas
mais um resultado de espada. Ajusta posições de propósito para obter imagens úteis.
São cenas de inspeção do programa, não uma partida inteira jogada por um usuário.

## tests/check_visual_parity.py

`capture_screen_hashes()` desenha 24 situações e calcula SHA-256 dos pixels RGB.
--save grava uma referência; sem ele compara com a referência existente.

É útil para detectar mudança visual acidental durante refatoração. Um hash diferente
mostra que pixels mudaram, não explica se a mudança foi desejada ou um erro.
Uma mudança intencional do título exige revisar a imagem e atualizar essa referência.

## tests/fixtures/visual_baseline_windows.json

Guarda os 24 nomes de situação e hashes esperados, não imagens nem regras do jogo.
A referência é local a Windows/Pygame-ce e versões de fontes/SDL compatíveis.
Diferenças de renderização em outro ambiente não provam sozinhas um defeito mecânico.

## Como interpretar o resultado dos testes

A suíte protege vários contratos importantes, mas não há medição de cobertura de
linhas que autorize chamar isso de 100% de cobertura. Também não garante que todo
texto esteja aprovado, toda combinação aleatória seja equilibrada ou a API externa
esteja sempre disponível. O título provisório foi um exemplo de revisão visual
necessária além de verificar se a navegação funciona.
