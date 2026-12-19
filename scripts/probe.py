"""Prove the real OpenPLC MW/coil mapping; run only with probe.st loaded."""
import time

from pymodbus.client import ModbusTcpClient


def main():
    with ModbusTcpClient('127.0.0.1', port=1502, timeout=2) as client:
        for value in (0, 1, 0):
            response = client.write_register(1024, value)
            assert not response.isError(), response
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                read = client.read_coils(0, count=1)
                assert not read.isError(), read
                if read.bits[0] == bool(value):
                    break
                time.sleep(.02)
            else:
                raise AssertionError('Output did not follow the input')
            print(f'HR[1024]={value} -> coil[0]={int(read.bits[0])}')


if __name__ == '__main__':
    main()
