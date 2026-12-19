# Validação observada — 19/12/2026

## Ambiente e versões

macOS arm64, Docker Desktop com contêineres Linux, Engine 29.10.1, Node 24.20.0,
Python local 3.9.6 e Python do simulador em contêiner 3.12.11. OpenPLC v3 revisão
`b5d41356dab4aeadca0dd7ca64ba542f870b595d`; editor/MatIEC e imagens fixados em
[versions.json](../config/versions.json). FUXA executado: **1.2.9-2654**.

## Provas executadas

| Verificação | Resultado observado |
|---|---|
| Inspeção inicial | pasta vazia, remoto vazio; nenhuma instrução AGENTS ou alteração de usuário a sobrescrever |
| Entrada/saída Modbus antes de expandir lógica | holding[1024] escrito 0/1/0, coil[0] leu 0/1/0 no OpenPLC real |
| Parser e PLCGenerator oficiais | PLCopen XML validado, redes LD exportadas sem erros/avisos |
| MatIEC e runtime oficial | C gerado, compilado, núcleo OpenPLC executando tarefa de 20 ms |
| Modelo Python | 7 testes unitários passaram |
| Integração IEC real | 15 cenários passaram; sem servidor Modbus substituto |
| Suíte completa local final | **22 passed in 84.20s**; [JUnit](pytest-results.xml), incluindo regressão de simultaneidade |
| Lint e sintaxe | Ruff e compileall passaram |
| Docker Compose | config validada; build/start de OpenPLC, planta e FUXA executados |
| IHM exportada | importada na instância FUXA real; 61 widgets nativos e tags dinâmicas |
| Navegador ponta a ponta | A/B/A, congestionamento, recuperação e emergência simulada passaram; nenhum pageerror |
| Perda do simulador | indicação de dados da planta desatualizados, alarme 2, motor desligado; retorno não rearma |
| Perda do CLP | FUXA mostra CLP desconectado; reboot inicia parado, Recovery=1 e saídas zero |

Resultados: [probe](modbus-probe.json), [IHM](hmi-e2e.json),
[comunicação da IHM](hmi-comms.json), [captura ABA](hmi-aba.png),
[congestionamento](hmi-jam.png), [heartbeat](hmi-heartbeat.png) e
[CLP desconectado](hmi-disconnected.png). São capturas de execução, não mockups.

O teste do navegador usa contadores relativos ao valor inicial, pois os testes
de integração anteriores já podem ter confirmado peças. A captura principal
num runtime limpo demonstra A=2, B=1, Total=3. O teste adiciona depois uma peça B
para comprovar recuperação; isso explica o total final do relatório.

## Como reproduzir os cenários de integração

```bash
docker compose --profile demo stop simulator
docker compose up -d --build openplc
.venv/bin/python -m scripts.wait_plc
RUN_OPENPLC_TESTS=1 .venv/bin/python -m pytest -q --junitxml=build/openplc.xml
docker compose --profile demo up -d --build
.venv/bin/python scripts/import_hmi.py
npm ci
npx playwright install chromium
npm run test:hmi
npm run test:hmi-comms
```

No Windows, use o Python da venv em `Scripts` e defina
`$env:RUN_OPENPLC_TESTS='1'` antes do pytest. O teste de comunicação interrompe
intencionalmente apenas os serviços desta bancada e os inicia novamente.

Cobertura IEC: permissivos e prioridade de parada, ABA com destino retido,
saída incorreta, sensor mantido/confirmado repetidamente, timeouts de leitura e
saída, falha de atuação/retorno do desviador, primeira causa, emergência com peça
retida, heartbeat e ausência de partida automática, parada normal/remoção,
entrada inesperada e saída já ativa bloqueando partida.
O 15º cenário IEC cobre perda de posição junto com confirmação de saída na mesma
atualização. Antes da correção, reproduziu contagem 5 em vez de 4; a avaliação
da posição foi movida para antes do sequenciador/contagem e o teste foi mantido.
Os testes de navegador aguardam avanço do ScanCounter entre comandos, evitando
usar uma indicação de rearme já presente no cache como confirmação de um novo
comando. Rearme e partida simultâneos são intencionalmente rejeitados pelo CLP.

## Limites da evidência

- Instalação/GUI do OpenPLC Editor no Windows e Docker Desktop no Windows não
  foram executados aqui. Parser/gerador oficiais e o caminho por contêineres
  foram exercitados. Instruções Windows documentadas por equivalência, sem
  alegar certificação dessa plataforma.
- Os testes não medem deadline de segurança de hardware. A ordem LD/ST garante
  desligamento no scan em que a lógica reconhece a condição; transporte Modbus,
  SO e jitter não são determinísticos.
- Não há carga com múltiplas peças, retenção de produção ou migração validada a v4.

## Entrega GitHub

Base `main` criada a partir do repositório vazio com commit de inicialização.
Entrega pela [PR #1](https://github.com/tavysmikael/plc-conveyor-automation/pull/1),
integrada porque controle, mapa, planta e IHM partilham um contrato único; os
commits separam controle e supervisão.
Regras consultadas: nenhuma ruleset aplicável e branch sem proteção; nenhuma
configuração foi alterada. A autenticação disponível do Git foi utilizada em
memória para a API, sem persistir/exibir o segredo.

A [primeira execução remota](https://github.com/tavysmikael/plc-conveyor-automation/actions/runs/50511216247)
passou nos três jobs, incluindo OpenPLC real e IHM em Ubuntu 24.04/amd64. Ela
precede a regressão adicional de simultaneidade. Os checks da versão final e o
estado de integração estão na [PR/checks](https://github.com/tavysmikael/plc-conveyor-automation/pull/1/checks)
e no [histórico da CI](https://github.com/tavysmikael/plc-conveyor-automation/actions/workflows/ci.yml).
O merge é condicionado aos checks da revisão mais recente; resultados locais
ou de revisão anterior não os substituem.
