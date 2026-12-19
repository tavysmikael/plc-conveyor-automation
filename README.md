# Esteira virtual de classificação com CLP

Bancada de automação industrial para portfólio de Engenharia de Computação:
**OpenPLC executa LD/ST**, Python simula uma planta física com uma peça por vez e
FUXA oferece a operação por Modbus TCP. Classifica tipos A/B em dois destinos,
conta somente passagens confirmadas e trata falhas com recuperação controlada.

**Sem hardware. A emergência é uma entrada exclusivamente simulada**, identificada
na IHM. Este projeto não comanda equipamentos reais e não implementa função de
segurança industrial certificada. Serviços publicados somente em localhost.

![Captura real da IHM FUXA ligada ao OpenPLC e à planta Python](evidence/hmi-aba.png)

## Execução rápida no Windows 11

Pré-requisitos gratuitos: Git, Python 3.12, Docker Desktop com contêineres Linux
e WSL2 habilitado. Inicie Docker Desktop. Node.js 24 só é necessário para teste
automatizado do navegador. OpenPLC Editor é opcional para inspecionar/editar LD.
Reserve alguns GB para a primeira compilação e acesso aos repositórios oficiais.

PowerShell, a partir de um checkout limpo:

```powershell
git clone https://github.com/tavysmikael/plc-conveyor-automation.git
cd plc-conveyor-automation
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/bootstrap.py
.\.venv\Scripts\python.exe scripts/build_plc.py
docker compose --profile demo up -d --build
.\.venv\Scripts\python.exe scripts/import_hmi.py
```

Abra **http://127.0.0.1:1881**. Aguarde “Planta comunicando” e “CLP online”.
Clique **REARME → PARTIDA → Inserir A / Inserir B**. A linha inicia parada, exige
rearme e não liga motor até receber uma peça. A fila respeita Ready do CLP.
O primeiro build compila o runtime oficial, MatIEC e dependências em Linux.

Caso a pasta local já exista, trabalhe nela e comece na criação do ambiente;
não clone por cima de alterações. Não é necessário instalar OpenPLC nativo no
Windows nem configurar um adaptador de rede físico.

```powershell
docker compose --profile demo logs -f simulator
docker compose --profile demo stop
# Retomar serviços exige observar alarmes, limpar peça quando necessário,
# rearmar e dar uma NOVA partida na IHM.
docker compose --profile demo up -d
```

Não execute dois simuladores na mesma instância do CLP. Para usar Python no host,
pare primeiro o serviço simulator e rode:

```powershell
docker compose --profile demo stop simulator
.\.venv\Scripts\python.exe -m simulator.run --demo
```

`--demo` enfileira A/B/A; os comandos de rearme e partida continuam sendo do
operador. O modo sem `--demo` recebe inserções pela IHM. A planta preserva a peça
durante parada normal, mas sua memória não persiste ao encerrar o processo.

## Linux/macOS e caminho da CI

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/bootstrap.py
.venv/bin/python scripts/build_plc.py
docker compose --profile demo up -d --build
.venv/bin/python scripts/import_hmi.py
```

Execução observada em macOS arm64 com Docker Desktop/Linux. As instruções de
Windows são o caminho equivalente por contêineres Linux; Windows não foi
executado nesta sessão. A CI usa Ubuntu 24.04 e Python 3.9/3.12. O workflow
está em [ci.yml](.github/workflows/ci.yml); seu status remoto consta no
[relatório de validação](evidence/validation.md).

## Arquitetura e responsabilidades

```mermaid
flowchart LR
  H[FUXA · IHM\nlocalhost:1881] -->|FC16 · comandos e pedidos de simulação| P[OpenPLC v3\nLD + ST · tarefa 20 ms]
  P -->|FC3 · estados, alarmes e contadores| H
  S[Python · planta virtual\nposição, física e sensores] -->|FC16 · MW0–9 e heartbeat| P
  P -->|FC1 · motor e desviador / FC3 · Ready| S
  H -.->|pedido em MW20–28, consumido por Python| S
```

- **OpenPLC:** única autoridade de estado, permissivos, destino, saídas, alarmes
  e contagem. `PermissivesLD` e `OutputsLD` são redes Ladder executáveis.
- **ST:** supervisões TON, captura do tipo, sequência, primeira causa e contagem
  na saída. Chama LD antes da sequência e na habilitação final no mesmo ciclo.
- **Python:** geometria, atraso do atuador, fila e sensores. A junção segue a
  posição física do desviador; o tipo da peça não decide a rota na planta.
- **FUXA:** lê dados reais e escreve somente comandos/pedidos explícitos; não
  possui widgets que escrevem saídas ou contadores.

| Cliente | Endereço de serviço | Observação |
|---|---|---|
| Python no host / testes | `127.0.0.1:1502` | encaminhado ao Modbus do CLP |
| Python no Compose | `openplc:502` | DNS da rede interna |
| FUXA no Compose | `openplc:502` | não usar localhost dentro do contêiner |
| Navegador | `http://127.0.0.1:1881` | interface e API FUXA locais |

O runtime automatizado inicia diretamente o núcleo oficial e habilita Modbus
pelo servidor interativo interno. O painel administrativo OpenPLC não é exposto.
Nenhum serviço requer acesso a GPIO, USB, rede industrial ou modo privilegiado.

## Máquina de estados

Line separado de PieceStep: **parada / operando / falha**. Qualquer falha ou
parada normal remove as saídas; a etapa fica preservada até recuperação.

```mermaid
stateDiagram-v2
  [*] --> Parada: boot · saídas zero · Recovery=1
  Parada --> Parada: limpar planta + rearme válido
  Parada --> Livre: nova partida + permissivos
  Livre --> Classificacao: borda Entry
  Classificacao --> Posicionamento: presença válida · captura A/B
  Posicionamento --> Confirmacao: posição esperada confirmada
  Confirmacao --> Liberacao: borda saída correta · conta uma vez
  Liberacao --> Retorno: planta vazia e sensores livres
  Retorno --> Livre: repouso confirmado
  Livre --> Parada: parada normal
  Classificacao --> Parada: parada normal · peça retida
  Confirmacao --> Falha: saída incorreta / timeout / posição inválida
  Posicionamento --> Falha: atuação excedeu tempo
  Classificacao --> Falha: leitura não chegou
  Livre --> Falha: emergência simulada / heartbeat / sequência
  Falha --> Parada: causa resolvida + peça removida + rearme
```

Todos os estados operacionais obedecem parada/emergência/heartbeat, mesmo quando
o diagrama omite uma seta por legibilidade. Tabela completa de transições,
saídas por etapa, alarmes 0–11 e decisões em [design.md](docs/design.md).

Tempos centralizados em [timing.json](config/timing.json): classificação 3500 ms,
saída 4500 ms, atuação/retorno 1200 ms, liberação 1800 ms e heartbeat 1200 ms.
Modelo: 0,5 m/s, classificação em 0,9 m, junção em 1,65 m e saída em 2,2 m;
atuador leva 250 ms. São margens sobre deslocamentos nominais e polling 50 ms.

## Tabela de sinais e endereços

Mapa completo com **tag, tipo, direção, origem, endereço IEC, índice do cliente,
inicial e descrição**: [io.csv](config/io.csv). Todos os registros são UINT de
16 bits, inicializados em zero no CLP; AtHome e Empty passam a 1 com o primeiro
update da planta vazia. Recovery é colocado em 1 no boot. BOOL só nas duas coils.

| Tags | IEC | Índice Modbus base zero | Escritor → leitores |
|---|---|---|---|
| Entry, ClassPresence, TypeB | MW0–2 | holding 1024–1026 | Python → CLP/FUXA |
| ExitA, ExitB | MW3–4 | holding 1027–1028 | Python → CLP/FUXA |
| AtB, AtHome | MW5–6 | holding 1029–1030 | Python → CLP/FUXA |
| EStopSim, Empty, Heartbeat | MW7–9 | holding 1031–1033 | Python → CLP/FUXA |
| StartCmd, StopCmd, ResetCmd | MW16–18 | holding 1040–1042 | FUXA → CLP consome/zera |
| InsertA, InsertB | MW20–21 | holding 1044–1045 | FUXA → Python consome/zera |
| JamClass, JamExit, ActuatorFail | MW22–24 | holding 1046–1048 | FUXA → Python, nível 0/1 |
| EStopRequest, WrongExit, HoldExit | MW25–27 | holding 1049–1051 | FUXA/testes → Python, nível 0/1 |
| ClearPlant | MW28 | holding 1052 | FUXA → Python consome/zera |
| Line, PieceStep, Alarm | MW32–34 | holding 1056–1058 | CLP → FUXA/Python |
| CountA, CountB, Total | MW35–37 | holding 1059–1061 | CLP → FUXA |
| Ready, Destination, HeartbeatEcho | MW38–40 | holding 1062–1064 | CLP → planta/FUXA |
| ScanCounter, Recovery | MW41–42 | holding 1065–1066 | CLP → FUXA |
| MotorStatus, DiverterStatus, PermitStatus | MW43–45 | holding 1067–1069 | CLP → FUXA |
| HeartbeatStatus | MW46 | holding 1070 | CLP → FUXA |
| Motor, Diverter | QX0.0–0.1 | coil 0–1 | LD final → planta |

FUXA 1.2.9: holding[1024] = `memaddress=400000`, `address=1025` (base um).
Essa diferença foi observada no driver e validada na IHM real. Python usa base
zero. [Prova inicial](evidence/modbus-probe.json): escrita 0/1/0 em MW0 refletiu
0/1/0 em QX0.0 no runtime real, antes da expansão da lógica.

Cliques escrevem 1 até consumo/zero pelo CLP; assim não dependem da duração de
um pulso comparada ao polling. Comandos rejeitados também são consumidos.
Falhas têm botões explícitos de ativar/liberar. Espere o consumo entre cliques
repetidos do mesmo botão; dois cliques antes dele equivalem a um pedido.

## Abrir LD/ST, compilar e carregar

1. Instale o [OpenPLC Editor oficial](https://github.com/thiagoralves/OpenPLC_Editor)
   para Windows. As revisões efetivamente utilizadas estão em
   [versions.json](config/versions.json); o bootstrap baixa essas fontes.
2. No editor: **File → Open**, selecione [project.xml](plc/project.xml). Inspecione
   `PermissivesLD` e `OutputsLD` em Ladder e `Conveyor` em ST. A tarefa Main é 20 ms.
3. **File → Generate Program As…** exporta para
   [conveyor.st](plc/generated/conveyor.st). O equivalente headless já testado é
   `python scripts/build_plc.py`: usa parser e PLCGenerator oficiais e valida XML.
4. `docker compose restart openplc` carrega o exportado, chama o compilador oficial
   `compile_program.sh`, gera C e inicia o núcleo OpenPLC com hardware layer vazio.
   Confira `docker compose logs openplc`: **Compilation finished successfully!**.
5. O CLP reinicia parado, contadores não retentivos zeram e novo rearme/partida
   são exigidos. Não recompilar no meio de uma demonstração que deseja preservar.

Fontes de autoria: [sequence.st.in](plc/sequence.st.in), redes construídas em
[build_plc.py](scripts/build_plc.py) e [timing.json](config/timing.json).
O XML versionado permite importação direta; a pasta `plc/generated` guarda a
exportação revisável usada pelo runtime. Arquivos C/binários e dependências ficam
fora do Git. Se editar pelo editor, exporte antes de reiniciar e reconcilie a
alteração nos fontes de autoria; regenerar substitui o XML/exportado.

A importação gráfica do editor Windows não foi executada aqui. Foram testados
parser XML, gerador oficial das redes e compilação/execução real do resultado.
Detalhes e fontes oficiais consultadas em [design.md](docs/design.md).

## Restaurar a IHM

O projeto nativo é [conveyor.fuxap](hmi/conveyor.fuxap), com tags Modbus, sinótico,
widgets dinâmicos e eventos de botões. `python scripts/import_hmi.py` restaura
pela API local e substitui o projeto FUXA desta bancada. Alternativa na interface:
**Editor → Open Project**, escolha esse arquivo. Ajustes persistem no volume
`fuxa-data`; exporte pela opção de salvar projeto para preservá-los antes de
reimportar. `python scripts/build_hmi.py` regenera o exportável.

As imagens FUXA/Python estão fixadas por digest e o runtime/editor por revisão.
O OpenPLC **v3 está EOL**, escolhido aqui pela composição LD/ST e compilação
reproduzidas. A bancada é local e virtual; não representa recomendação de runtime
para produção. Atualizações de versões exigem repetir as provas de integração.

## Demonstração de aproximadamente três minutos

1. **0:00–0:40:** apresentar a arquitetura, heartbeat e partida bloqueada até
   rearme. Rearmar, partir e inserir A, B, A; observar motor, posição B,
   confirmação e retorno. Num runtime recém-iniciado, A=2, B=1, Total=3.
2. **0:40–1:20:** “Congest. leitura”, inserir A e aguardar ~3,5 s. Ler a causa,
   observar motor/desviador desligados e nenhuma contagem adicional.
3. **1:20–2:00:** “Liberar leitura”, “Remover peça / limpar fila”, REARME.
   Mostrar que o motor continua parado. PARTIDA, inserir B e confirmar produção.
4. **2:00–2:40:** inserir A e acionar **EMERGÊNCIA SIMULADA** durante movimento.
   Liberar emergência e tentar rearmar: peça retida impede retorno. Remover,
   rearmar e dar nova partida. Explicar por que isso não é segurança certificada.
5. **2:40–3:00:** mostrar testes/evidências e a separação entre controle IEC,
   modelo físico e IHM. Opcional: parar o simulator e observar heartbeat perdido.

Na parada normal com peça, aplica-se a mesma regra de remoção explícita antes
do próximo ciclo. Não contabilizar peças cujo destino não foi confirmado.

## Verificação

Python (PowerShell usa `.\.venv\Scripts\python.exe` no lugar de `.venv/bin/python`):

```bash
.venv/bin/python -m ruff check . --exclude vendor
.venv/bin/python -m pytest -q -m 'not integration'
docker compose --profile demo stop simulator
docker compose up -d --build openplc
.venv/bin/python -m scripts.wait_plc
RUN_OPENPLC_TESTS=1 .venv/bin/python -m pytest -q --junitxml=build/openplc.xml
```

No PowerShell, antes do último comando: `$env:RUN_OPENPLC_TESTS='1'` e depois
execute o Python sem o prefixo `RUN_OPENPLC_TESTS=1`. Testes de integração exigem
propriedade exclusiva do simulador e alteram a bancada; não rode durante operação
manual. São esperas por condições com timeout, contra o **OpenPLC real**.

Ponta a ponta pelo navegador, com Node.js 24:

```bash
docker compose --profile demo up -d --build
.venv/bin/python scripts/import_hmi.py
npm ci
npx playwright install chromium
npm run test:hmi
npm run test:hmi-comms
```

O teste de comunicação interrompe e restaura somente os serviços desta bancada.
No runner Ubuntu, a instalação do navegador usa `npx playwright install
--with-deps chromium`. O workflow executa lint, testes Python, exportação LD/ST,
build OpenPLC, cenários reais e cliques FUXA; publica JUnit, logs e capturas.
**Configurar workflow não equivale a uma execução verde no GitHub.** Veja o
[relatório com resultados observados e pendências](evidence/validation.md).

Repetir somente a prova de comunicação requer programa isolado, não o sequenciador:

```powershell
docker compose --profile demo stop simulator fuxa
$env:PLC_PROGRAM='probe.st'
docker compose up -d --force-recreate openplc
.\.venv\Scripts\python.exe -m scripts.wait_plc --probe
.\.venv\Scripts\python.exe scripts/probe.py
Remove-Item Env:PLC_PROGRAM
docker compose --profile demo up -d --force-recreate
```

O modo `--probe` aguarda Modbus sem exigir o mapa de estados/ScanCounter completo.
O [probe.py](scripts/probe.py) só pode ser usado com [probe.st](plc/probe.st).

## O que explicar em entrevista

- Por que o CLP é a autoridade e a planta não conhece a decisão lógica de rota.
- Composição LD/ST no mesmo scan e um único escritor das saídas finais.
- Captura do tipo validada por presença, retenção do destino e contagem por evento.
- Intertravamento de movimento/repouso, timeouts dimensionados e primeira causa.
- Recuperação com peça retida, prioridade de parada e ausência de partida automática.
- Heartbeat da planta versus conexão da IHM, mailboxes e base de endereçamento.
- Diferença entre testes de modelo, runtime IEC real e teste visual ponta a ponta.

## Limitações e roadmap

Uma peça ativa por vez; fila em memória; sem inércia/deslizamento/rede determinística;
contadores voláteis UINT limitados a 65535; sem autenticação industrial ou hardware.
Falhas WrongExit e HoldExit estão disponíveis no mapa e nos testes, não em botões
adicionais da tela principal. Não há histórico de produção persistente.

Próximas expansões: runtime v4 com revalidação, rastreamento de várias peças,
receitas, retenção de contadores e histórico. Fontes do runtime/editor são baixadas
oficialmente e conservam suas próprias licenças; veja [NOTICE](NOTICE).
