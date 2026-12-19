#!/bin/bash
set -euo pipefail
cd /workdir/webserver
cp /project/plc/${PLC_PROGRAM:-generated/conveyor.st} st_files/conveyor.st
./scripts/compile_program.sh conveyor.st
./core/openplc &
runtime_pid=$!
trap 'kill "$runtime_pid"; wait "$runtime_pid"' TERM INT EXIT
python3 - <<'PY'
import socket
import time
for attempt in range(100):
    try:
        with socket.create_connection(('127.0.0.1', 43628), timeout=1) as s:
            s.sendall(b'start_modbus(502)\n')
            print(s.recv(1024).decode(), flush=True)
        break
    except OSError:
        time.sleep(.1)
else:
    raise SystemExit('OpenPLC interactive server unavailable')
PY
wait "$runtime_pid"
