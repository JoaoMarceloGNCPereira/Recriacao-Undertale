# Distribuição e verificação

O projeto reúne menu inicial, configurações, três encontros, ACT com IA,
inventário, quatro minijogos de arma e dez padrões de defesa. A batalha termina
por vitória em combate, misericórdia ou derrota.

## Rendição e resolução dos turnos

Acrescentei rendição por força para o sapo com até 25% do HP e para os gêmeos
com até 20%. O inimigo precisa estar vivo. Depois de um golpe que libera MERCY,
o menu oferece poupar ou continuar lutando, sem contra-ataque imediato.

O arquimago não se rende por pouca vida. Sua rendição depende do ACT e da meta
de 85, mantendo a fraqueza por boas piadas.

`act_turn_spent` registra se uma resposta ainda precisa cobrar uma defesa.
Reler uma resposta cujo turno já foi resolvido não cobra outra defesa.
Uma nova resposta sem convencimento continua gastando turno.

## A pasta dist/

`dist` é abreviação de distribuição. Ela é gerada pelo PyInstaller e contém a
versão Windows pronta para execução, separada do código-fonte:

```text
dist/
  BattlePrototype/
    BattlePrototype.exe
    _internal/
    .env.example
  BattlePrototype-Windows.zip
```

`_internal/` reúne o Python, as bibliotecas e os recursos do pacote. O EXE
depende dessa pasta. O ZIP contém a distribuição completa para transporte.
O funcionamento pelo código-fonte, iniciado com `run.bat`, não depende de `dist/`.

A pasta é ignorada pelo Git e pode ser recriada. Não é um arquivo perdido nem
uma biblioteca adicional usada pelo código durante o desenvolvimento.

## Geração do pacote

Usei PyInstaller 6.22.0 em modo de pasta. `requirements-build.txt` separa a
ferramenta de empacotamento das bibliotecas necessárias para jogar.
`scripts/build.ps1` prepara o build e inclui imagens, fonte, efeitos e músicas.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

A saída fica em `dist/BattlePrototype/BattlePrototype.exe`. A distribuição
precisa da pasta inteira, não só do EXE. A configuração real fica em `.env`
ao lado do executável, criada a partir de `.env.example`. Minha chave não
é incluída no build. Somente ACT precisa de internet e de uma chave válida.

O EXE é específico de Windows. A apresentação será no meu computador.
A execução em Mac ainda depende de preparação e teste nesse sistema.

## Diagnóstico e testes

O modo `--self-test` carrega telas, sprites, armas, padrões e imports da IA,
sem enviar mensagens. O relatório JSON indica `passed: true` quando conclui:

```powershell
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
.\dist\BattlePrototype\BattlePrototype.exe --self-test --report "$PWD\artifacts\previews\exe_self_test.json"
```

Validei o pacote iniciando o EXE diretamente pelo Windows. O processo retornou
código 0 e carregou três sprites, dez padrões e quatro armas. Não testei esse
pacote em uma segunda máquina.

A versão distribuída foi gerada no fechamento funcional. A limpeza de código
e as reações de menu vieram depois; por isso, `run.bat` executa o código atual,
e um novo build é necessário para levar essas mudanças ao EXE.

A suíte atual contém 128 testes sem rede. Também fiz chamadas reais ao ACT:
no teste dos gêmeos, os dois responderam e discordaram sobre o pé usado na saudação.
O score foi 10 naquela resposta; as falas e avaliações podem variar.

## Limites do projeto

Mantive o foco nas batalhas. O nome definitivo ainda está pendente. Não há lobby
explorável, loja ou salvamento de progresso. Cada encontro começa com vida e
mochila novas; as configurações duram enquanto o programa está aberto.

Os números de dano e dificuldade são parâmetros de balanceamento. O F3 permite
experimentar cada padrão sem depender do sorteio.

## Referências do empacotamento

O build usa `--add-data` e o modo em pasta descritos na documentação do
[PyInstaller](https://pyinstaller.org/en/stable/usage.html) e na seção de
[inclusão de recursos](https://pyinstaller.org/en/stable/spec-files.html#adding-files-to-the-bundle).
`app_paths.py` distingue recursos internos do pacote e configuração externa.
