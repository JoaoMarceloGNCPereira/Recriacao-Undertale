# Fechamento funcional para apresentação

O ciclo principal está implementado: título, configurações, seleção dos três
encontros, ACT com IA, ITEMS, MERCY, quatro minijogos de arma, dez padrões de
defesa, vitória por combate, vitória pacífica e derrota. F3 permite inspecionar
e testar os padrões específicos. Sprites e áudio estão integrados.

## Últimas lacunas corrigidas

- Sapo pode se render ao chegar a 25% do HP; gêmeos, a 20%. Uma tentativa fatal
  ainda derrota: MERCY exige que o inimigo esteja vivo. Depois de um ataque que
  libera rendição, o menu oferece poupar ou continuar atacando, sem contra-ataque
  imediato. O botão usa a mesma cor da rendição por conversa.
- O arquimago não implora por pouca vida. Sua rendição continua via ACT,
  preservando a fraqueza por boas piadas e a meta de 85.
- A resposta do ACT pode ser relida após sair dela e sobreviver à defesa.
  Esse histórico não cobra outra defesa: `act_turn_spent` registra se ainda há
  uma ação para resolver. Uma nova resposta não convencida continua gastando turno.

## Executável Windows

Execute `scripts/build.ps1` pelo PowerShell depois de preparar `.venv` com
`run.bat`. O script instala apenas a ferramenta de build na mesma `.venv` e usa
PyInstaller 6.22.0. `requirements-build.txt` fica separado das dependências para jogar.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build.ps1
```

A saída é `dist/BattlePrototype/BattlePrototype.exe`. Copie **a pasta inteira**,
incluindo `_internal/`; não apenas o EXE. É uma distribuição em pasta, sem
instalador, feita para Windows. O Python e as bibliotecas necessários acompanham
o jogo. Imagens, fonte, efeitos e as quatro músicas acompanham o pacote.

Para usar ACT, copie `.env.example` para `.env` ao lado do EXE e preencha a chave.
A chave real do projeto não é incluída no build. As outras ações não precisam
de internet. Não há salvamento de progresso; cada encontro começa do zero.

O modo de diagnóstico offline abre as telas, carrega os três sprites, exercita
os dez padrões e as quatro armas e verifica os imports do cliente de IA:

```powershell
$env:SDL_VIDEODRIVER = 'dummy'
$env:SDL_AUDIODRIVER = 'dummy'
.\dist\BattlePrototype\BattlePrototype.exe --self-test --report "$PWD\artifacts\previews\exe_self_test.json"
```

O JSON precisa indicar `passed: true`. Esse modo não envia mensagens à IA.
É uma verificação do pacote; ainda é necessário ensaiar a apresentação na máquina
que será usada, conferindo volume, resolução e acesso ao ACT. Testar no próprio
Windows não equivale a testar uma segunda máquina.

## O que é opcional ou decisão do autor

- Nome definitivo: `GAME_TITLE` ainda usa um título provisório.
- Lobby explorável: extra previsto se houver tempo; a seleção de inimigos já
  permite demonstrar todos os encontros.
- Recompensas, loja e progresso persistente: não necessários ao trabalho focado
  em batalhas. As configurações atuais duram enquanto o programa fica aberto.
- Valores de dificuldade podem ser ajustados usando os botões F3.
- A próxima limpeza deve revisar documentos históricos e organização sem mudar
  as regras recém-fechadas.

## Resultado da revisão

- 125 testes automatizados passaram, além do smoke test e da formatação.
- A referência visual foi atualizada apenas pelas novas instruções de MERCY
  do sapo e dos gêmeos.
- O EXE retornou código 0 e relatório `passed: true`, com três sprites, dez
  padrões, quatro armas e imports da IA disponíveis. Não foi chamado pelo Python
  da `.venv`: o processo foi iniciado diretamente pelo Windows.
- Uma chamada real ao ACT dos gêmeos respondeu com falas de ambos e discordância
  sobre qual pé inicia a saudação. O score foi 10; é um exemplo, não resposta fixa.
- O pacote não contém `.env` real. Há um ZIP local de aproximadamente 37 MiB em
  `dist/BattlePrototype-Windows.zip`. Extraia antes de abrir o EXE.
- Build, ZIP e relatórios ficam fora do Git. O repositório contém o script para
  reproduzir a geração, os testes e esta explicação.

## Base técnica do pacote

O build usa o modo em pasta e `--add-data`, conforme a documentação oficial:
[uso do PyInstaller](https://pyinstaller.org/en/stable/usage.html) e
[inclusão de arquivos](https://pyinstaller.org/en/stable/spec-files.html#adding-files-to-the-bundle).
`app_paths.py` já diferencia recursos internos e configuração externa ao EXE.
