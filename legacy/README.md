# Protótipos históricos

Os cinco arquivos Python desta pasta foram retirados na limpeza final porque
nenhum deles era importado pelo jogo ou pelos testes. Antes da retirada, foi
guardado um snapshot local em `artifacts/history/source_before_cleanup.zip`.
O arquivo contém também o código e a documentação anteriores à limpeza.
O histórico Git até o commit `b5e8c73` preserva a mesma versão dos protótipos.

- `Buttons.py`, `Renderer.py`: primeiros testes da interface e da bola branca.
- `BattleSystem.py`: primeira experiência de conversa em background.
- `AttackPatterns.py`: esboço inicial de ataque, sem implementação.
- `Exemplo_pygame.py`: calculadora gráfica usada como referência de eventos.

Os nomes acima identificam entradas do ZIP e caminhos no histórico Git.
Os exemplos podem depender de nomes e bibliotecas da época em que foram escritos.
O ponto de entrada mantido é `Main.py`. Para estudar a versão atual, siga `game.py`,
`battle/`, `models/`, `ai/`, `audio/`, `debug/` e `ui/`.
