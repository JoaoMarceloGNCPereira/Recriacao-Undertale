# Protótipos históricos

Retirei os cinco arquivos Python desta pasta na limpeza final porque nenhum
deles era importado pelo jogo ou pelos testes. Antes da retirada, guardei um
snapshot local. Na seleção final das imagens, removi os backups temporários.
O histórico Git até o
commit `b5e8c73` preserva os protótipos e a documentação anterior à limpeza.

- `Buttons.py`, `Renderer.py`: primeiros testes da interface e da bola branca.
- `BattleSystem.py`: primeira experiência de conversa em background.
- `AttackPatterns.py`: esboço inicial de ataque, sem implementação.
- `Exemplo_pygame.py`: calculadora gráfica usada como referência de eventos.

Os nomes acima identificam caminhos no histórico Git.
Os exemplos podem depender de nomes e bibliotecas da época em que foram escritos.
O ponto de entrada atual é `Main.py`. O funcionamento está dividido entre
`game.py`, `battle/`, `models/`, `ai/`, `audio/`, `debug/` e `ui/`.
