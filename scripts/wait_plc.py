"""Wait for the compiled real runtime to expose the expected status map."""
import sys
import time

from simulator.modbus import Link

link = Link()
deadline = time.monotonic() + 120
while time.monotonic() < deadline:
    try:
        if '--probe' in sys.argv:
            link.outputs()
            print('OpenPLC probe Modbus available')
        else:
            status = link.status()
            initial_scan = status['scan']
            time.sleep(.1)
            assert link.status()['scan'] != initial_scan
            print('OpenPLC scanning:', link.status())
        break
    except Exception:
        link.close()
        time.sleep(.5)
else:
    raise SystemExit('OpenPLC build/start failed; inspect docker compose logs openplc')
link.close()
