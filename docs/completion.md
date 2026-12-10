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

`dist` é abreviação de distribuição. Ela contém somente os ZIPs prontos para envio.
O conteúdo do download Windows, depois de extraído, é:

```text
AncientTales/
    AncientTales.exe
    _internal/
    .env.example
    LEIA-ME.txt
```

`_internal/` reúne o Python, as bibliotecas e os recursos do pacote. O EXE
depende dessa pasta. A pasta inteira pode ser compactada em ZIP para transporte.
O funcionamento pelo código-fonte, iniciado com `run.bat`, não depende de `dist/`.

A pasta é ignorada pelo Git e pode ser recriada. Não é um arquivo perdido nem
uma biblioteca adicional usada pelo código durante o desenvolvimento.

## Geração do pacote

Usei PyInstaller 6.22.0 em modo de pasta. `requirements-build.txt` separa a
ferramenta de empacotamento das bibliotecas necessárias para jogar.
`scripts/build.ps1` instala essas dependências e chama `scripts/build.py`,
que inclui imagens, fonte, efeitos e músicas e verifica o aplicativo antes do ZIP.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

A saída fica em `dist/AncientTales-Windows.zip`. O aplicativo local fica em
`build/Windows/package/AncientTales/AncientTales.exe`. O download precisa da pasta
inteira, não só do EXE. A configuração real fica em `.env` ao lado do executável,
criada a partir de `.env.example`. Minha chave não é incluída no build.
Somente ACT precisa de internet e de uma chave válida.

O mesmo script roda no GitHub Actions com Python 3.12 em três sistemas:
Windows x64, macOS 15 Intel e macOS 15 Apple Silicon. Cada execução instala as
dependências, roda a suíte, gera o aplicativo e executa seu diagnóstico offline.
Os pacotes Mac têm como alvo macOS 15 ou mais novo; não prometo compatibilidade
com versões anteriores. A geração no Actions não substitui testar manualmente
na máquina do professor. O aplicativo não tem assinatura de distribuição Apple.

No Mac Intel, a versão atual de `cryptography`, dependência indireta da IA,
precisa ser compilada. Configurei `OPENSSL_STATIC=1` e o caminho do OpenSSL do
Homebrew antes da instalação. Assim, a extensão incorpora seu OpenSSL e não
depende da outra versão de `libssl.3.dylib` que acompanha o Python empacotado.
O diagnóstico detectou esse conflito ao importar o cliente da IA no aplicativo
Intel; compilar o jogo sem executar esse teste não teria revelado o problema.
O procedimento está descrito na [instalação do cryptography](https://cryptography.io/en/latest/installation/).

No Mac, o ZIP contém `AncientTales.app`, `.env.example` e `LEIA-ME.txt`.
O `.env` fica fora do `.app`, na pasta que o contém. `app_paths.config_path`
reconhece essa estrutura. A compactação usa `ditto` para preservar permissões
e links internos do aplicativo; no Windows, usa o ZIP da biblioteca padrão.

O workflow `.github/workflows/delivery.yml` pode ser executado manualmente no
Actions. Ao enviar uma tag iniciada por `v`, o job de publicação só roda se os
três pacotes passarem; então cria uma Release com os ZIPs, o PowerPoint e o PDF.
O link permanente para a entrega é:
https://github.com/JoaoMarceloGNCPereira/Recriacao-Undertale/releases/latest

## Diagnóstico e testes

O modo `--self-test` carrega telas, sprites, armas, padrões e imports da IA,
sem enviar mensagens. O relatório JSON indica `passed: true` quando conclui:

```powershell
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
.\build\Windows\package\AncientTales\AncientTales.exe --self-test --report "$PWD\build\Windows\self_test.json"
```

Validei o pacote iniciando o EXE diretamente pelo Windows. O processo retornou
código 0 e carregou três sprites, dez padrões e quatro armas. Não testei esse
pacote em uma segunda máquina.

A distribuição antiga foi substituída pelo pacote de entrega com o nome AncientTales.
`run.bat` executa o código atual. Um novo build pode ser gerado com o script acima.

A suíte atual contém 130 testes sem rede, incluindo a configuração externa do Mac.
Também fiz chamadas reais ao ACT:
no teste dos gêmeos, os dois responderam e discordaram sobre o pé usado na saudação.
O score foi 10 naquela resposta; as falas e avaliações podem variar.

## Limites do projeto

AncientTales mantém o foco nas batalhas. Não há lobby
explorável, loja ou salvamento de progresso. Cada encontro começa com vida e
mochila novas; as configurações duram enquanto o programa está aberto.

Os números de dano e dificuldade são parâmetros de balanceamento. O F3 permite
experimentar cada padrão sem depender do sorteio.

## Referências do empacotamento

O build usa `--add-data` e o modo em pasta descritos na documentação do
[PyInstaller](https://pyinstaller.org/en/stable/usage.html) e na seção de
[inclusão de recursos](https://pyinstaller.org/en/stable/spec-files.html#adding-files-to-the-bundle).
`app_paths.py` distingue recursos internos do pacote e configuração externa.
