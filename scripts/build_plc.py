"""Create PLCopen LD/ST project and export through the official editor generator.

Only the adapter for headless project metadata lives here; LD semantics and
network traversal belong to the unmodified, pinned PLCGenerator.
"""
import csv
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as E

ROOT = Path(__file__).resolve().parents[1]
UTF8 = 'utf-8'
NS = 'http://www.plcopen.org/xml/tc6_0201'
E.register_namespace('', NS)
E.register_namespace('xhtml', 'http://www.w3.org/1999/xhtml')


def node(parent, element, **attrs):
    return E.SubElement(parent, '{%s}%s' % (NS, element), {k: str(v) for k, v in attrs.items()})


INPUTS = ['Entry', 'ClassPresence', 'TypeB', 'ExitA', 'ExitB', 'AtB', 'AtHome',
          'EStopSim', 'Empty', 'Heartbeat']
COMMANDS = {16: 'StartCmd', 17: 'StopCmd', 18: 'ResetCmd'}
SIM = {20: 'InsertA', 21: 'InsertB', 22: 'JamClass', 23: 'JamExit',
       24: 'ActuatorFail', 25: 'EStopRequest', 26: 'WrongExit', 27: 'HoldExit', 28: 'ClearPlant'}
STATUS = {32: 'Line', 33: 'PieceStep', 34: 'Alarm', 35: 'CountA', 36: 'CountB',
          37: 'Total', 38: 'Ready', 39: 'Destination', 40: 'HeartbeatEcho',
          41: 'ScanCounter', 42: 'Recovery', 43: 'MotorStatus', 44: 'DiverterStatus',
          45: 'PermitStatus', 46: 'HeartbeatStatus'}
DESCRIPTIONS = {
    'Entry': 'Presença na entrada', 'ClassPresence': 'Presença que valida a leitura do tipo',
    'TypeB': '1=tipo B; capturar somente com ClassPresence', 'ExitA': 'Presença na saída principal A',
    'ExitB': 'Presença na saída desviada B', 'AtB': 'Realimentação: desviador em B',
    'AtHome': 'Realimentação: desviador em repouso', 'EStopSim': 'Emergência exclusivamente simulada',
    'Empty': '1=nenhuma peça na esteira; fila não ocupa a esteira', 'Heartbeat': 'Incremento a cada atualização da planta',
    'StartCmd': 'Mailbox partida: 1 até consumo pelo CLP', 'StopCmd': 'Mailbox parada: prioridade sobre partida',
    'ResetCmd': 'Mailbox rearme: nunca equivale à partida', 'InsertA': 'Enfileirar A; Python consome',
    'InsertB': 'Enfileirar B; Python consome', 'JamClass': 'Nível de congestionamento antes da leitura',
    'JamExit': 'Nível de congestionamento antes da saída', 'ActuatorFail': 'Nível: congela posição do desviador',
    'EStopRequest': 'Nível de emergência SIMULADA solicitado na IHM', 'WrongExit': 'Nível: troca sensor de saída',
    'HoldExit': 'Nível: retém confirmação na saída', 'ClearPlant': 'Remover peça e fila somente parado; Python consome',
    'Line': '0=parada 1=operando 2=falha', 'PieceStep': '0/10/20/30/40/50; ver máquina de estados',
    'Alarm': 'Primeira causa latente 0..11', 'CountA': 'Produção A confirmada pelo CLP',
    'CountB': 'Produção B confirmada pelo CLP', 'Total': 'Total oficial = A + B, limitado a 65535',
    'Ready': 'Permissão CLP para liberar uma nova peça', 'Destination': 'Destino capturado: 0=nenhum 1=A 2=B',
    'HeartbeatEcho': 'Último heartbeat observado pelo CLP', 'ScanCounter': 'Contador cíclico de varreduras; rollover UINT',
    'Recovery': '1=recuperação exige limpeza e rearme', 'MotorStatus': 'Espelho somente leitura de QX0.0',
    'DiverterStatus': 'Espelho somente leitura de QX0.1', 'PermitStatus': 'Resultado dos permissivos LD',
    'HeartbeatStatus': '1=heartbeat da planta saudável', 'Motor': 'Comando final LD para motor virtual',
    'Diverter': 'Comando final LD: 1=desviar para B',
}


def variable(group, name, kind='BOOL', address=None, initial=None):
    attrs = {'name': name}
    if address:
        attrs['address'] = address
    var = node(group, 'variable', **attrs)
    typ = node(var, 'type')
    if kind in ('BOOL', 'UINT', 'TIME', 'UDINT'):
        node(typ, kind)
    else:
        node(typ, 'derived', name=kind)
    if initial is not None:
        node(node(var, 'initialValue'), 'simpleValue', value=initial)


def ld_block(pous, name, inputs, networks):
    pou = node(pous, 'pou', name=name, pouType='functionBlock')
    interface = node(pou, 'interface')
    group = node(interface, 'inputVars')
    for inp in inputs:
        variable(group, inp)
    group = node(interface, 'outputVars')
    for output, contacts in networks:
        variable(group, output)
    ld = node(node(pou, 'body'), 'LD')
    for row, (output, contacts) in enumerate(networks):
        base = row * 20
        rail = node(ld, 'leftPowerRail', localId=base + 1, height=40, width=3)
        node(rail, 'position', x=0, y=50 + row * 100)
        node(node(rail, 'connectionPointOut', formalParameter=''), 'relPosition', x=3, y=20)
        previous = base + 1
        for col, contact in enumerate(contacts):
            element = node(ld, 'contact', localId=base + col + 2, height=30, width=50, negated='false')
            node(element, 'position', x=80 + col * 130, y=50 + row * 100)
            cp = node(element, 'connectionPointIn')
            node(cp, 'relPosition', x=0, y=20)
            node(cp, 'connection', refLocalId=previous)
            node(node(element, 'connectionPointOut'), 'relPosition', x=50, y=20)
            node(element, 'variable').text = contact
            previous = base + col + 2
        coil = node(ld, 'coil', localId=base + 18, height=30, width=50, negated='false')
        node(coil, 'position', x=700, y=50 + row * 100)
        cp = node(coil, 'connectionPointIn')
        node(cp, 'relPosition', x=0, y=20)
        node(cp, 'connection', refLocalId=previous)
        node(node(coil, 'connectionPointOut'), 'relPosition', x=50, y=20)
        node(coil, 'variable').text = output


def build():
    root = E.Element('{%s}project' % NS)
    node(root, 'fileHeader', companyName='Portfolio', productName='Virtual conveyor', productVersion='1.0', creationDateTime='2026-12-19T12:00:00')
    header = node(root, 'contentHeader', name='Conveyor', modificationDateTime='2026-12-19T12:00:00')
    coords = node(header, 'coordinateInfo')
    for lang in ('fbd', 'ld', 'sfc'):
        node(node(coords, lang), 'scaling', x=10, y=10)
    types = node(root, 'types')
    node(types, 'dataTypes')
    pous = node(types, 'pous')
    ld_block(pous, 'PermissivesLD', ['EmergencyHealthy', 'HeartbeatHealthy'],
             [('Permit', ['EmergencyHealthy', 'HeartbeatHealthy'])])
    ld_block(pous, 'OutputsLD', ['Permit', 'Running', 'NoFault', 'MotorRequest', 'DiverterRequest', 'DiverterWindow'],
             [('Motor', ['Permit', 'Running', 'NoFault', 'MotorRequest']),
              ('Diverter', ['Permit', 'Running', 'NoFault', 'DiverterWindow', 'DiverterRequest'])])
    pou = node(pous, 'pou', name='Conveyor', pouType='program')
    local = node(node(pou, 'interface'), 'localVars')
    rows = []
    all_mw = dict(enumerate(INPUTS))
    all_mw.update(COMMANDS)
    all_mw.update(STATUS)
    for index, name in sorted(all_mw.items()):
        variable(local, name, 'UINT', f'%MW{index}', 0)
    for index, name in sorted({**all_mw, **SIM}.items()):
        owner = 'Python' if index < 10 else 'FUXA/CLP consome' if index < 20 else 'FUXA/Python consome' if index < 30 else 'CLP'
        rows.append([name, 'UINT', 'entrada' if index < 30 else 'saida', owner, f'%MW{index}', 'holding', 1024 + index, 0, DESCRIPTIONS[name]])
    for name, addr in [('Motor', '%QX0.0'), ('Diverter', '%QX0.1')]:
        variable(local, name, 'BOOL', addr, 'FALSE')
        rows.append([name, 'BOOL', 'saida', 'CLP/OutputsLD', addr, 'coil', 0 if name == 'Motor' else 1, 0, DESCRIPTIONS[name]])
    for name in ['HbOK', 'HbSeen', 'MotorRequest', 'DiverterRequest', 'DiverterWindow', 'Start', 'Stop', 'Reset', 'WasEntry', 'WasExitA', 'WasExitB', 'EdgeEntry', 'EdgeA', 'EdgeB', 'Clean', 'PositionOK', 'Booted']:
        variable(local, name)
    for name in ['LastHeartbeat', 'NewFault']:
        variable(local, name, 'UINT', initial=0)
    for name, kind in [('Perm', 'PermissivesLD'), ('Gate', 'OutputsLD'), ('HbTimer', 'TON'), ('ClassTimer', 'TON'), ('ExitTimer', 'TON'), ('ActTimer', 'TON'), ('ClearTimer', 'TON'), ('HomeTimer', 'TON')]:
        variable(local, name, kind)
    timing = json.loads((ROOT / 'config/timing.json').read_text(encoding=UTF8))
    code = (ROOT / 'plc/sequence.st.in').read_text(encoding=UTF8)
    for key, value in timing.items():
        code = code.replace('{{' + key + '}}', str(value))
    E.SubElement(node(node(pou, 'body'), 'ST'), '{http://www.w3.org/1999/xhtml}p').text = code
    configs = node(node(root, 'instances'), 'configurations')
    resource = node(node(configs, 'configuration', name='Config0'), 'resource', name='Res0')
    task = node(resource, 'task', name='Main', priority=0, interval=f"T#{timing['scan_ms']}ms")
    node(task, 'pouInstance', name='Inst0', typeName='Conveyor')
    E.indent(root)
    E.ElementTree(root).write(ROOT / 'plc/project.xml', encoding='utf-8', xml_declaration=True)
    with (ROOT / 'config/io.csv').open('w', encoding=UTF8, newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['tag', 'type', 'direction', 'owner', 'iec', 'table', 'client_index', 'initial', 'description'])
        writer.writerows(rows)


def export():
    sys.path.insert(0, str(ROOT / 'vendor/OpenPLC_Editor/editor'))
    import fake_wx  # noqa: F401 -- official CLI support, no GUI runtime required
    from plcopen import LoadProject
    from plcopen.structures import StdBlckDct
    from PLCGenerator import GenerateCurrentProgram
    project, error = LoadProject(str(ROOT / 'plc/project.xml'))
    if error:
        raise RuntimeError(error)

    class Metadata:
        def GetBaseType(self, kind):
            return kind

        def GetConfigurationExtraVariables(self):
            return []

        def GetBlockType(self, name, inputs=None):
            pou = project.getpou(name)
            if pou is not None:
                return pou.getblockInfos()
            for blocks in StdBlckDct.values():
                for _, block in blocks:
                    if block['name'] == name:
                        return block
            return None

    errors, warnings = [], []
    chunks = GenerateCurrentProgram(Metadata(), project, errors, warnings)
    if errors:
        raise RuntimeError(errors)
    (ROOT / 'plc/generated').mkdir(exist_ok=True)
    (ROOT / 'plc/generated/conveyor.st').write_text(''.join(chunk[0] for chunk in chunks), encoding=UTF8)
    print('Official PLCGenerator export OK', warnings)


if __name__ == '__main__':
    build()
    export()
