# Decisões de engenharia

## Composição executável LD/ST

[project.xml](../plc/project.xml) contém dois blocos LD (`PermissivesLD` e
`OutputsLD`) e um programa ST (`Conveyor`). O gerador **oficial e sem modificações**
do OpenPLC Editor percorre as redes Ladder e produz a representação IEC equivalente
em [conveyor.st](../plc/generated/conveyor.st), compilada pelo MatIEC do runtime.
O adaptador headless fornece apenas metadados de tipos e projeto; não interpreta
redes nem substitui a lógica por Python.

Ordem dentro da tarefa Main de 20 ms, prioridade 0, instância Inst0:

1. Consumir comandos, atualizar supervisão do heartbeat e bordas de sensores.
2. Chamar `PermissivesLD`: emergência simulada liberada E heartbeat saudável.
3. Avaliar falhas e posição esperada antes de qualquer avanço/contagem.
4. Aplicar prioridade de parada e executar a sequência ST somente sem falha.
5. Chamar `OutputsLD`: permissivo E linha operando E ausência de falha E solicitação;
   o desviador exige também a janela de desvio.
6. Publicar espelhos e salvar bordas para o próximo ciclo.

A chamada `Gate(... Motor => Motor, Diverter => Diverter)` é o único ponto que
escreve QX0.0 e QX0.1. Se a condição de parada/falha for reconhecida no ciclo,
as saídas são removidas na atualização desse ciclo. Isso demonstra comportamento
operacional; não constitui garantia de tempo real nem função de segurança.

## Estado operacional

| Line | Significado | Saídas / partida |
|---|---|---|
| 0 | Parada | saídas desligadas; partida só com Recovery=0, planta limpa e permissivo |
| 1 | Operando | saídas conforme etapa e LD; partida extra é consumida e ignorada |
| 2 | Falha latente | saídas desligadas; partida rejeitada |

Boot: Line=0, Recovery=1, Alarm=0, contadores e saídas zero. Primeiro heartbeat
não parte a linha. Rearme válido exige Empty=1, sensores de produto livres,
AtHome=1, AtB=0, emergência liberada e heartbeat saudável. Limpa alarme, etapa e
destino, mantém Line=0. Nova partida é obrigatória.

Prioridade no mesmo ciclo: **falha → parada → rearme → partida → sequência**.
Primeiro motivo permanece latente até rearme válido. Se duas falhas forem
reconhecidas juntas, a ordem é emergência, heartbeat, plausibilidade/sequência,
temporizações. Rearme e partida simultâneos nunca partem.

## Etapa da peça

| PieceStep | Transição | Motor solicitado | Desviador solicitado | Supervisão |
|---|---|---|---|---|
| 0 Livre | Ready=1 com planta limpa; borda Entry → 10 | não | não | saída/classificação inesperada falha |
| 10 Até classificação | ClassPresence=1 captura TypeB e vai a 20 | sim | não | 3500 ms |
| 20 Posicionando | A exige repouso; B exige AtB; confirmação → 30 | não | B | 1200 ms |
| 30 Até saída | borda da saída esperada conta uma vez → 40 | sim | B | 4500 ms, posição supervisionada |
| 40 Liberando | Empty e sensores livres → 50 | sim | B | 1800 ms, posição supervisionada |
| 50 Retorno | AtHome=1, AtB=0 → 0; limpa destino | não | não | 1200 ms |

Presença na classificação e tipo são sinais independentes. TypeB só é capturado
na etapa 10 quando ClassPresence=1. O teste ABA altera o tipo após a captura e
prova a retenção do destino. Para B, o motor para durante posicionamento; só
retoma após confirmação de posição. O repouso também é exigido para A.

## Alarmes e recuperação

| Alarm | Primeiro motivo | Contagem |
|---|---|---|
| 1 | Emergência **simulada** | peça não confirmada não conta |
| 2 | Heartbeat sem mudança por 1200 ms durante operação | retorno da rede não rearma |
| 3 | Entrada fora da etapa 0, classificação inesperada ou entrada sem repouso | nova peça não aceita |
| 4 | Peça não chegou à classificação | não conta |
| 5 | Peça não chegou à saída | não conta |
| 6 | Desviador não confirmou ou perdeu posição durante transporte | interrompe sequência |
| 7 | Saída incorreta ou saída ativa fora da janela | confirmação incorreta não conta |
| 8 | Desviador não retornou ao repouso | peça já confirmada permanece contada |
| 9 | Sensor de produto/saída não liberou | confirmação válida não duplica |
| 10 | AtHome e AtB simultâneos | plausibilidade inválida |
| 11 | Total atingiu 65535 antes de nova confirmação | evita overflow UINT |

Toda falha trava Line=2 e desliga ambas as saídas. Etapa 40 ignora novas bordas da
mesma saída para contagem: a única transição que conta é 30 → 40. Total=A+B.
Falha posterior de liberação/retorno não desfaz uma confirmação válida.
Perda de posição e confirmação recebidas na mesma atualização geram alarme 6
antes de contar: o teste de regressão injeta ambos os sinais no mesmo FC16.

Parada normal no meio do ciclo desliga as saídas, preserva peça/etapa/contadores
e seta Recovery=1. Não é uma pausa retomável. Corrigir causas, usar **Remover peça /
limpar fila**, aguardar repouso, rearmar e partir. A remoção virtual só é aceita
com Line diferente de 1 e motor desligado, esvazia peça e fila sem contabilizar
produto não confirmado. Não limpa níveis de injeção: liberar a causa separadamente.
Rearme e liberação da emergência não religam o motor.

## Geometria e dimensionamento

[timing.json](../config/timing.json) centraliza supervisões, scan, polling e
parâmetros físicos. Depois de alterar, regenerar ST e reiniciar o CLP.

| Grandeza | Valor | Margem nominal |
|---|---|---|
| Velocidade | 0,5 m/s | sem inércia |
| Entrada | 0–0,12 m | pulso de 240 ms em movimento |
| Classificação | 0,9–1,1 m | chegada em ~1,8 s versus timeout 3,5 s |
| Junção | 1,65 m | 0,75 m depois da leitura; esteira para para posicionar |
| Saída | 2,2–2,4 m | pulso de 400 ms; timeout 4,5 s desde etapa 30 |
| Liberação física | 2,55 m | ~0,7 s após início do pulso; timeout 1,8 s |
| Desviador | 250 ms | timeout de 1200 ms |
| CLP / Python / FUXA | 20 / 50 / 100 ms | sensores permanecem vários polls |
| Heartbeat | 1200 ms | ~24 polls da planta |

Congestionamentos param fisicamente a peça em 0,55 m ou 1,8 m. `dt` da planta é
limitado a 100 ms para não saltar janelas; uma máquina excessivamente lenta deve
falhar por supervisão. O CLP usa TON IEC, não conta atualizações Modbus. O motor
não acompanha o polling da IHM e a IHM não faz decisões de sequência.

## Endereçamento observado e comandos

[io.csv](../config/io.csv) contém tag, tipo, direção, origem, endereço, índice do
cliente, valor inicial e descrição. FC3 lê MW; FC16 escreve blocos; FC1 lê QX.
A prova inicial exercitou FC6 também: MW0 → holding[1024], QX0.0 → coil[0].
No **FUXA 1.2.9 executado**, memaddress=400000 e address=1025 representam
holding[1024], pois o driver subtrai 1. Os vínculos usam **ID global da tag**.
O dispositivo interno ID 0 deve constar nos dispositivos. Sua conexão vale 0
desligada, 3 desatualizada e 5 online; não se confunde com heartbeat da planta.
Essas diferenças foram verificadas em código da imagem e por leitura/escrita real.

Um clique escreve 1 na mailbox; o CLP lê e zera mesmo se rejeitar. Start, Stop
e Reset têm caixas independentes, evitando perda de pulso e repetição cíclica.
Python consome InsertA/B e ClearPlant do mesmo modo. Falhas são níveis 1/0 com
botões explícitos de ativação/liberação. Dois cliques no mesmo botão antes do
consumo coalescem em um pedido; não são uma fila de comandos. A fila física
comporta 100 peças, mas só libera uma quando o CLP publica Ready.

## Fontes oficiais

- [Runtime v3 e Dockerfile, revisão usada](https://github.com/thiagoralves/OpenPLC_v3/tree/b5d41356dab4aeadca0dd7ca64ba542f870b595d)
- [Mapa Modbus implementado](https://github.com/thiagoralves/OpenPLC_v3/blob/b5d41356dab4aeadca0dd7ca64ba542f870b595d/webserver/core/modbus.cpp)
- [Compilador oficial do runtime](https://github.com/thiagoralves/OpenPLC_v3/blob/b5d41356dab4aeadca0dd7ca64ba542f870b595d/webserver/scripts/compile_program.sh)
- [Editor e submódulos fixados](https://github.com/thiagoralves/OpenPLC_Editor/tree/2b4add40ec9bdb84d0768503ce26a6b7517268ba)
- [Gerador PLCopen/LD/ST oficial](https://github.com/thiagoralves/editor/blob/d18889e683840eb6e721c0d5538be9119aff64fd/PLCGenerator.py)
- [Documentação oficial FUXA](https://github.com/frangoteam/FUXA/wiki)
- [Código e releases FUXA](https://github.com/frangoteam/FUXA)

Versões e hashes em [versions.json](../config/versions.json). O v3 está EOL;
foi escolhido como bancada virtual com ferramenta/compilação reproduzidas, sem
hardware. Migração para runtime v4 é expansão futura e exige repetir a validação.
