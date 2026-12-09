# Reações no menu da batalha

`battle/flavor_text.py` reúne 54 frases: três variantes de seis situações para
cada inimigo. Há reações ao golpe recebido, golpe errado, pouca vida, defesa
perfeita do jogador, defesas perfeitas consecutivas e defesa em que o jogador
sofreu dano. Sapo mantém medo e frustração, gêmeos discutem detalhes bobos,
e o arquimago mistura irritação com humor sobre ossos.

O controlador avisa `BattleFlavor` ao resolver o ataque. Antes de cada defesa,
zera `defense_hits`; cada contato que realmente causa dano incrementa a contagem.
Ao sobreviver, registra o resultado. Duas ou mais defesas perfeitas seguidas
usam frases de irritação maior; sofrer dano quebra essa sequência.

O sorteio acontece apenas ao registrar o acontecimento. Desenhar, reler ou
abrir e fechar menus não sorteia novamente. A mesma situação evita repetir sua
última variante. As duas linhas podem combinar a reação ao golpe e à esquiva.
Mensagens de misericórdia têm prioridade para não esconder que MERCY foi liberado.

As frases são locais e não usam Gemini, não alteram o score, não aumentam dano
nem tornam projéteis mais difíceis. Trata-se de apresentação das regras existentes.
O início do encontro mantém a apresentação simples antes de ocorrer uma ação.

Os testes verificam estabilidade, ausência de repetição imediata, sequência de
defesas perfeitas e prioridade da misericórdia. A suíte passou a 128 testes.
Imagens, capturas e builds anteriores foram preservados; para ver as frases
novas no código atual, inicie por `run.bat`.
