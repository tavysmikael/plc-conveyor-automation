"""The network adapter owns no process decisions or counts."""
import time

from pymodbus.client import ModbusTcpClient


class Link:
    def __init__(self, host='127.0.0.1', port=1502):
        self.client = ModbusTcpClient(host, port=port, timeout=1, retries=0)

    @staticmethod
    def checked(response):
        if response.isError():
            raise ConnectionError(str(response))
        return response

    def read(self, mw, count=1):
        return self.checked(self.client.read_holding_registers(1024 + mw, count=count)).registers

    def write(self, mw, values):
        if isinstance(values, int):
            values = [values]
        self.checked(self.client.write_registers(1024 + mw, values))

    def outputs(self):
        return self.checked(self.client.read_coils(0, count=2)).bits[:2]

    def status(self):
        values = self.read(32, 14)
        keys = ['line', 'step', 'alarm', 'a', 'b', 'total', 'ready', 'destination',
                'hb_echo', 'scan', 'recovery', 'motor', 'diverter', 'permit']
        return dict(zip(keys, values))

    def command(self, mw, timeout=2):
        self.write(mw, 1)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.read(mw)[0] == 0:
                return
            time.sleep(.01)
        raise TimeoutError(f'Command MW{mw} not acknowledged')

    def close(self):
        self.client.close()
