"""Generate a native FUXA 1.2.9 export. Widgets bind to real Modbus tags."""
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTF8 = 'utf-8'
items = {}
parts = []


def text(x, y, label, size=16, color='#c3d2e4', weight=400):
    parts.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="sans-serif" font-size="{size}" font-weight="{weight}">{html.escape(label)}</text>')


def rect(x, y, w, h, color, radius=12):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{color}"/>')


def prop(tag, device='openplc'):
    return {'events': [], 'variableId': tag, 'variable': tag, 'variableSrc': device,
            'alarmId': '', 'alarmSrc': '', 'alarm': '', 'alarmColor': ''}


def widget(identity, kind, properties, content, label):
    items[identity] = {'id': identity, 'type': kind, 'name': label, 'label': label, 'property': properties}
    parts.append(f'<g id="{identity}" type="{kind}">{content}</g>')


def value(tag, x, y, size=30):
    widget('VAL_' + tag, 'svg-ext-value', prop(tag),
           f'<text x="{x}" y="{y}" fill="#f3f7fc" font-size="{size}" font-family="sans-serif">—</text>', tag)


def lamp(tag, x, y, device='openplc', colors=('#415069', '#31d6a4')):
    properties = prop(tag, device)
    properties['ranges'] = [{'type': 'range', 'min': 0, 'max': 4 if device == '0' else 0, 'color': colors[0]},
                            {'type': 'range', 'min': 5 if device == '0' else 1, 'max': 5 if device == '0' else 1, 'color': colors[1]}]
    widget('LAMP_' + tag, 'svg-ext-gauge_semaphore', properties,
           f'<circle cx="{x}" cy="{y}" r="8" fill="#415069"/>', tag)


def button(tag, x, y, label, setting='1', color='#214a65', width=170):
    identity = f'HXB_{tag}_{setting}'
    properties = prop(tag)
    properties['events'] = [{'type': 'click', 'action': 'onSetValue', 'actparam': setting}]
    widget(identity, 'svg-ext-html_button', properties,
           f'<rect x="{x}" y="{y}" width="{width}" height="40" rx="6" fill="{color}"/>'
           f'<foreignObject x="{x}" y="{y}" width="{width}" height="40" id="H-{identity}">'
           f'<BUTTON xmlns="http://www.w3.org/1999/xhtml" id="B-{identity}" class="md-btn md-btn-raised" '
           f'style="width:100%;height:100%;border:0;border-radius:6px;background:{color};color:#ffffff;font-size:14px;cursor:pointer">'
           f'{html.escape(label)}</BUTTON></foreignObject>', label)


def enum_text(tag, mapping, x, y, size=20):
    for number, label in mapping.items():
        identity = f'TEXT_{tag}_{number}'
        reference = tag
        # Native Value widget actions can animate literal text without overwriting it.
        properties = {'events': [], 'actions': [
            {'type': 'hide', 'variableId': reference, 'range': {'min': 0, 'max': 65535}},
            {'type': 'show', 'variableId': reference, 'range': {'min': number, 'max': number}}]}
        color = '#ff917d' if tag == 'Alarm' and number else '#e8f1fb'
        widget(identity, 'svg-ext-value', properties,
               f'<text x="{x}" y="{y}" fill="{color}" font-family="sans-serif" font-size="{size}">{html.escape(label)}</text>', label)


def main():
    tags = {}
    with (ROOT / 'config/io.csv').open(encoding=UTF8, newline='') as stream:
        rows = csv.DictReader(stream)
        for row in rows:
            if row['table'] != 'holding':
                continue  # The HMI never exposes writable physical output coils.
            tag = row['tag']
            writable = 1040 <= int(row['client_index']) <= 1052
            tags[tag] = {'id': tag, 'name': tag, 'type': 'UInt16', 'memaddress': '400000',
                         'address': str(int(row['client_index']) + 1), 'divisor': 1, 'format': 0,
                         'access': 'RW' if writable else 'R'}
    rect(0, 0, 1280, 900, '#0c1526', 0)
    text(36, 42, 'CONVEYOR / LAB 01', 28, '#f3f7fc', 700)
    text(36, 70, 'Classificação de produtos · OpenPLC + Python + FUXA', 15)
    text(925, 40, 'BANCADA 100% VIRTUAL', 17, '#31d6a4', 700)
    text(925, 65, 'Uma peça em processamento por vez', 14)

    rect(28, 94, 1224, 92, '#17243a')
    text(48, 120, 'ESTADO DA LINHA', 12)
    enum_text('Line', {0: 'PARADA', 1: 'OPERANDO', 2: 'FALHA'}, 48, 157, 25)
    text(292, 120, 'ETAPA', 12)
    enum_text('PieceStep', {0: 'Livre', 10: 'Classificando', 20: 'Posicionando', 30: 'Até a saída', 40: 'Liberando', 50: 'Retorno'}, 292, 155)
    lamp('HeartbeatStatus', 600, 123)
    text(620, 129, 'Heartbeat da planta', 14)
    enum_text('HeartbeatStatus', {0: 'DADOS DA PLANTA DESATUALIZADOS', 1: 'Planta comunicando'}, 593, 158, 14)
    lamp('PlcConnection', 1008, 123, '0')
    text(1028, 129, 'FUXA ↔ CLP', 14)
    value('ScanCounter', 1015, 160, 19)
    text(1110, 159, 'scan', 12)
    enum_text('PlcConnection', {0: 'CLP DESCONECTADO', 3: 'DADOS CLP DESATUALIZADOS', 5: 'CLP online'}, 1008, 179, 11)

    rect(28, 202, 860, 274, '#17243a')
    text(48, 232, 'PROCESSO · SENSORES E ATUADORES', 13, '#8fa6c3', 700)
    parts.append('<path d="M80 327 H702 L815 327 M640 327 L757 417" fill="none" stroke="#334862" stroke-width="46" stroke-linejoin="round"/>')
    parts.append('<path d="M80 327 H702 L815 327 M640 327 L757 417" fill="none" stroke="#7892ad" stroke-width="2" stroke-dasharray="9 9"/>')
    for tag, x, label in [('Entry', 137, 'Entrada'), ('ClassPresence', 380, 'Classificação'), ('ExitA', 799, 'Saída A')]:
        lamp(tag, x, 283)
        text(x - 35, 267, label, 13)
    lamp('ExitB', 778, 414)
    text(798, 421, 'Saída B', 13)
    lamp('MotorStatus', 120, 403)
    text(139, 409, 'Motor', 14)
    enum_text('MotorStatus', {0: 'DESLIGADO', 1: 'LIGADO'}, 139, 434, 13)
    lamp('DiverterStatus', 495, 395)
    text(515, 400, 'Comando desviador', 14)
    lamp('AtHome', 484, 438)
    text(502, 444, 'Repouso', 12)
    lamp('AtB', 605, 438)
    text(622, 444, 'Posição B', 12)
    text(420, 285, 'Destino:', 12)
    enum_text('Destination', {0: '—', 1: 'A / principal', 2: 'B / desvio'}, 490, 285, 14)

    rect(904, 202, 348, 274, '#17243a')
    text(928, 233, 'PRODUÇÃO CONFIRMADA PELO CLP', 13, '#8fa6c3', 700)
    for tag, label, y in [('CountA', 'TIPO A', 288), ('CountB', 'TIPO B', 360), ('Total', 'TOTAL', 438)]:
        text(931, y, label, 17)
        value(tag, 1130, y + 5, 36)

    rect(28, 492, 1224, 80, '#252436')
    text(48, 519, 'ALARME ATIVO / PRIMEIRA CAUSA', 12, '#b4a6ba', 700)
    enum_text('Alarm', {0: 'Nenhum alarme', 1: 'Emergência SIMULADA acionada', 2: 'Heartbeat da planta perdido',
                       3: 'Entrada fora da sequência', 4: 'Peça não chegou à classificação', 5: 'Peça não chegou à saída',
                       6: 'Falha de posição do desviador', 7: 'Saída incorreta / inesperada', 8: 'Desviador não retornou',
                       9: 'Sensor de saída não liberou', 10: 'Sensores de posição contraditórios', 11: 'Limite de contagem atingido'}, 48, 549, 21)

    rect(28, 588, 1224, 83, '#17243a')
    text(48, 614, 'OPERAÇÃO', 13, '#8fa6c3', 700)
    button('StartCmd', 205, 609, 'PARTIDA', color='#14694f')
    button('StopCmd', 390, 609, 'PARADA', color='#85452e')
    button('ResetCmd', 575, 609, 'REARME', color='#285b8e')
    enum_text('Recovery', {0: 'Rearme concluído', 1: 'Remova a peça retida e rearme'}, 785, 636, 17)

    rect(28, 688, 1224, 168, '#1e2637')
    text(48, 715, 'SIMULAÇÃO · INJEÇÕES DE FALHA', 13, '#ffcc7b', 700)
    button('InsertA', 48, 733, 'Inserir A', width=140)
    button('InsertB', 200, 733, 'Inserir B', width=140)
    button('JamClass', 352, 733, 'Congest. leitura', width=165)
    button('JamExit', 529, 733, 'Congest. saída', width=165)
    button('ActuatorFail', 706, 733, 'Falhar desviador', width=165)
    button('EStopRequest', 883, 733, 'EMERGÊNCIA SIMULADA', color='#a53e40', width=340)
    # Explicit release buttons avoid pulse/toggle races and make cause correction clear.
    for tag, x, label, width in [('JamClass', 48, 'Liberar leitura', 170), ('JamExit', 230, 'Liberar saída', 170),
                                  ('ActuatorFail', 412, 'Reparar desviador', 180), ('EStopRequest', 604, 'Liberar emergência', 210)]:
        button(tag, x, 791, label, setting='0', color='#35445b', width=width)
    button('ClearPlant', 832, 791, 'Remover peça / limpar fila', color='#35445b', width=390)
    text(36, 883, 'Emergência exclusivamente simulada · sem hardware · sem função de segurança certificada', 13, '#8fa6c3')
    svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="900"><g>' + ''.join(parts) + '</g></svg>'
    view = {'id': 'conveyor', 'name': 'Esteira', 'type': 'svg', 'profile': {'width': 1280, 'height': 900, 'bkcolor': '#0c1526'},
            'items': items, 'variables': {}, 'svgcontent': svg}
    server = {'id': '0', 'name': 'FUXA Server', 'type': 'FuxaServer', 'enabled': True, 'property': {},
              'tags': {'PlcConnection': {'id': 'PlcConnection', 'name': 'PlcConnection', 'type': 'number',
                                         'memaddress': 'openplc', 'sysType': 1, 'init': 0}}}
    project = {'version': '1.00', 'devices': {'0': server, 'openplc': {'id': 'openplc', 'name': 'openplc', 'enabled': True,
                'type': 'ModbusTCP', 'polling': 100, 'property': {'address': 'openplc', 'port': 502, 'slaveid': 1, 'timeout': 800}, 'tags': tags}},
               'server': server, 'hmi': {'views': [view], 'layout': {'start': 'conveyor', 'zoom': 'autoresize', 'navigation': {'mode': 'void', 'items': []}, 'header': {}}}}
    (ROOT / 'hmi').mkdir(exist_ok=True)
    (ROOT / 'hmi/conveyor.fuxap').write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding=UTF8)
    print('FUXA export generated:', len(items), 'native widgets')


if __name__ == '__main__':
    main()
