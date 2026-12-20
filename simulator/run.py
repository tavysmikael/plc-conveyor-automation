"""Run with python -m simulator.run --demo. FUXA can enqueue more products."""
import argparse
import json
import logging
import os
import time
from pathlib import Path

from simulator.model import Plant
from simulator.modbus import Link

TIMING = json.loads((Path(__file__).resolve().parents[1] / 'config/timing.json').read_text(encoding='utf-8'))


class Simulation:
    def __init__(self, link, plant=None):
        self.link = link
        self.plant = plant or Plant(speed=TIMING['speed_m_s'], travel=TIMING['actuator_travel_s'])
        self.last_status = None

    def tick(self, dt=0.05, heartbeat=True):
        status = self.link.status()
        motor, diverter = self.link.outputs()
        requests = self.link.read(20, 9)
        for index, kind in [(0, 'A'), (1, 'B')]:
            if requests[index]:
                self.plant.enqueue(kind)
                self.link.write(20 + index, 0)
        for index, field in enumerate(['jam_class', 'jam_exit', 'actuator_fail', 'estop', 'wrong_exit', 'hold_exit'], 2):
            setattr(self.plant, field, bool(requests[index]))
        if requests[8]:
            self.plant.clear(stopped=status['line'] != 1, motor=motor)
            self.link.write(28, 0)
        old_hb = self.plant.heartbeat
        self.plant.step(dt, motor=motor, diverter=diverter, ready=status['ready'])
        if not heartbeat:
            self.plant.heartbeat = old_hb
        self.link.write(0, self.plant.sensors())
        self.last_status = status
        return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--host', default=os.getenv('PLC_HOST', '127.0.0.1'))
    parser.add_argument('--port', type=int, default=int(os.getenv('PLC_PORT', '1502')))
    parser.add_argument('--demo', action='store_true', help='enqueue A, B, A; reset/start remain operator commands')
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
    link = Link(args.host, args.port)
    simulation = Simulation(link)
    if args.demo:
        for kind in 'ABA':
            simulation.plant.enqueue(kind)
    previous = None
    last = time.monotonic()
    try:
        while True:
            started = time.monotonic()
            try:
                status = simulation.tick(min(.1, max(.001, started - last)))
                summary = (status['line'], status['step'], status['alarm'], status['total'])
                if summary != previous:
                    logging.info('PLC line=%s step=%s alarm=%s total=%s', *summary)
                    previous = summary
            except Exception as error:
                # Freeze physics on failed exchange; PLC heartbeat supervision stops it.
                logging.error('Communication failed; virtual movement frozen: %s', error)
                link.close()
                time.sleep(.5)
            last = started
            time.sleep(max(0, TIMING['poll_s'] - (time.monotonic() - started)))
    except KeyboardInterrupt:
        pass
    finally:
        link.close()


if __name__ == '__main__':
    main()
