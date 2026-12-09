# Sprites e Gêmeos Cavaleiros

Os arquivos fornecidos são `assets/Images/img.png` (sapo), `img_1.png`
(esqueleto) e `img_2.png` (os dois cavaleiros juntos).

`ui/enemy_sprite.py` concentra o carregamento e o desenho. Os caminhos usam
`resource_path()`, como os outros recursos, e não dependem da pasta de execução.
O futuro executável deverá incluir `assets/Images/` junto aos demais assets.

No carregamento, uma máscara identifica pixels que não são fundo escuro. O
retângulo que contém esses pixels remove as margens vazias para dimensionar a
figura visível, em vez de dimensionar o fundo da imagem. Não modificamos os PNGs.
Antes disso, desenhamos um retângulo preto de 40 × 34 pixels na posição (302, 340)
da imagem do esqueleto, cobrindo a pequena marca no canto direito.

Para caber no espaço disponível:

```text
escala = min(largura disponível / largura da figura,
             altura disponível / altura da figura)
```

A mesma escala é aplicada nos dois eixos, sem esticar ou achatar. A altura
normal é 164 pixels; ACT, ITEMS, FIGHT e defesa usam 112 para reservar espaço aos
painéis. Os gêmeos ficam naturalmente mais largos, com altura semelhante aos
outros personagens. Usamos `pygame.transform.scale()` para manter a pixel art.
Cada tamanho calculado é guardado em cache, evitando redimensionar a cada frame.

`BattleScreen._draw_enemy()` mostra o sprite e o nome. O F3 agora informa o
arquivo e se a arte foi carregada. O sapo dentro dos padrões de salto e língua
usa o mesmo PNG em tamanho menor. A colisão continua simples e circular.
Se faltar uma imagem, a batalha continua com uma figura de reserva.

## Os gêmeos continuam sendo um encontro

A classe existente `Knight` continua em uso, com nome `Twin Knights` e botão
`GEMEOS CAVALEIROS`. Mantivemos 180 HP, meta de convencimento 70 e os três padrões
de espada. Não criamos uma segunda vida, uma segunda chamada à API ou um segundo
score. Essa mudança é de apresentação e personalidade.

O prompt descreve dois irmãos honrados e certinhos, ambos defensores da justiça.
Eles podem discordar sobre detalhes bobos, como qual pé deve avançar primeiro,
mas concordam nos princípios. A IA pode escrever falas curtas com `Cavaleiro 1:`
e `Cavaleiro 2:` e alternar conversa com o jogador e entre os irmãos. A tag
SCORE é única e a rendição exige um acordo conjunto. Como toda resposta gerada,
as falas variam; não são um roteiro fixo.

## Verificação

`tests/test_enemy_sprites.py` verifica o carregamento dos três arquivos, proporção,
encaixe nas duas alturas, reserva para arquivo ausente e manutenção da entidade
única sem inicializar a API. A suíte totaliza 122 testes sem rede. A personalidade
foi atualizada no prompt, sem realizar chamadas reais à IA nesta etapa.

`tests/check_enemy_sprites.py` salva três capturas em `artifacts/previews/`.
A referência visual das telas foi atualizada pela substituição intencional dos
placeholders por sprites reais.
