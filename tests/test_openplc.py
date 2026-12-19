"""Acceptance scenarios executed against compiled OpenPLC, never a protocol mock.

Exclusive simulator ownership is required. Set RUN_OPENPLC_TESTS=1 explicitly.
"""
import os
import time

import pytest

from simulator.modbus import Link
from simulator.run import Simulation

pytestmark = [pytest.mark.integration,
              pytest.mark.skipif(os.getenv('RUN_OPENPLC_TESTS') != '1', reason='requires real OpenPLC')]


class Bench:
    def __init__(self):
        self.link = Link(os.getenv('PLC_HOST', '127.0.0.1'), int(os.getenv('PLC_PORT', '1502')))
        self.sim = Simulation(self.link)

    def wait(self, condition, timeout=9, *, heartbeat=True):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            status = self.sim.tick(heartbeat=heartbeat)
            if condition(status):
                return status
            time.sleep(.05)
        raise AssertionError(f'Timed out: {self.link.status()}, plant={self.sim.plant}')

    def settle(self, duration=.2, heartbeat=True):
        until = time.monotonic() + duration
        self.wait(lambda _: time.monotonic() >= until, timeout=duration + 1, heartbeat=heartbeat)

    def command(self, mw):
        self.link.write(mw, 1)
        self.wait(lambda _: self.link.read(mw)[0] == 0, timeout=2)

    def recover(self):
        self.command(17)
        self.link.write(22, [0] * 6)
        self.command(28)
        self.settle(.4)
        self.command(18)
        self.wait(lambda s: s['line'] == 0 and s['alarm'] == 0 and s['recovery'] == 0)

    def start(self):
        self.command(16)
        self.wait(lambda s: s['line'] == 1 and s['ready'] == 1)

    def piece(self, kind='A'):
        self.sim.plant.enqueue(kind)
        self.wait(lambda s: s['step'] == 10)

    def fault(self, alarm):
        status = self.wait(lambda s: s['line'] == 2)
        assert status['alarm'] == alarm
        assert self.link.outputs() == [False, False]
        return status


@pytest.fixture
def bench():
    bench = Bench()
    bench.recover()
    yield bench
    bench.recover()
    bench.link.close()


def test_start_permissives_and_stop_priority(bench):
    bench.link.write(25, 1)
    bench.settle()
    bench.command(16)
    bench.fault(1)
    bench.link.write(25, 0)
    bench.settle()
    assert bench.link.status()['line'] == 2
    bench.recover()
    # A single FC16 makes Start+Stop+Reset visible together in one input update.
    bench.link.write(16, [1, 1, 1])
    bench.settle()
    assert bench.link.status()['line'] == 0 and bench.link.outputs() == [False, False]
    bench.recover()
    bench.start()


def test_aba_counts_and_classification_latched(bench):
    baseline = bench.link.status()
    bench.start()
    for kind in 'ABA':
        bench.piece(kind)
        bench.wait(lambda s: s['step'] == 30)
        # After capture, the type value changes at source. Routing must not change.
        bench.sim.plant.product = 'B' if kind == 'A' else 'A'
        bench.wait(lambda s: s['ready'] == 1)
    final = bench.link.status()
    assert final['a'] - baseline['a'] == 2
    assert final['b'] - baseline['b'] == 1
    assert final['total'] - baseline['total'] == 3
    assert final['total'] == final['a'] + final['b']


def test_wrong_exit_no_count(bench):
    before = bench.link.status()['total']
    bench.link.write(26, 1)
    bench.start()
    bench.piece()
    bench.fault(7)
    assert bench.link.status()['total'] == before
    bench.command(17)
    assert bench.link.status()['line'] == 2  # stop never clears a latched fault


def test_held_exit_count_once_then_fault(bench):
    before = bench.link.status()['total']
    bench.link.write(27, 1)
    bench.start()
    bench.piece()
    bench.fault(9)
    bench.settle(.3)
    assert bench.link.status()['total'] == before + 1


@pytest.mark.parametrize('fault_mw,alarm', [(22, 4), (23, 5), (24, 6)])
def test_timeouts(bench, fault_mw, alarm):
    before = bench.link.status()['total']
    bench.link.write(fault_mw, 1)
    bench.start()
    bench.piece('B' if fault_mw == 24 else 'A')
    bench.fault(alarm)
    # Secondary emergency must not overwrite the first cause.
    bench.link.write(25, 1)
    bench.settle()
    assert bench.link.status()['alarm'] == alarm
    assert bench.link.status()['total'] == before


def test_emergency_retained_piece_and_no_auto_restart(bench):
    before = bench.link.status()['total']
    bench.start()
    bench.piece('B')
    bench.link.write(25, 1)
    bench.fault(1)
    bench.link.write(25, 0)
    bench.command(18)
    bench.command(16)
    assert bench.link.status()['line'] == 2  # retained entry sensor blocks reset
    bench.recover()
    bench.settle()
    assert bench.link.status()['line'] == 0
    assert bench.link.status()['total'] == before
    bench.start()


def test_heartbeat_loss_return_requires_reset_start(bench):
    bench.start()
    bench.piece()
    bench.wait(lambda s: s['alarm'] == 2, timeout=3, heartbeat=False)
    assert bench.link.outputs() == [False, False]
    bench.settle(.3)
    assert bench.link.status()['line'] == 2
    bench.recover()
    assert bench.link.status()['line'] == 0
    bench.start()


def test_normal_stop_retains_and_requires_clear(bench):
    before = bench.link.status()['total']
    bench.start()
    bench.piece()
    bench.command(17)
    position = bench.sim.plant.position
    bench.command(18)
    bench.command(16)
    bench.settle(.25)
    assert bench.sim.plant.position == position
    assert bench.link.status()['line'] == 0
    assert bench.link.status()['recovery'] == 1
    assert bench.link.status()['total'] == before
    bench.recover()
    bench.start()


def test_unexpected_new_entry(bench):
    bench.start()
    bench.piece()
    bench.wait(lambda _: bench.sim.plant.position > .3)
    bench.sim.plant.position = 0.0  # external second arrival / sequence violation
    bench.fault(3)


def test_output_already_high_blocks_start(bench):
    bench.sim.plant.held_a = True
    bench.settle()
    bench.command(16)
    assert bench.link.status()['line'] == 0
    assert not bench.link.outputs()[0]


def test_diverter_return_timeout_after_confirmed_b(bench):
    before = bench.link.status()['total']
    bench.start()
    bench.piece('B')
    bench.wait(lambda s: s['step'] == 40)
    bench.link.write(24, 1)  # keep actuator in B, prevent the mandatory home return
    bench.fault(8)
    assert bench.link.status()['total'] == before + 1


def test_correct_exit_cannot_repeat_count_during_release(bench):
    before = bench.link.status()['total']
    bench.link.write(27, 1)
    bench.start()
    bench.piece()
    bench.wait(lambda s: s['step'] == 40)
    # Change the retained confirmation low/high repeatedly for this same product.
    for _ in range(3):
        bench.sim.plant.held_a = False
        bench.link.write(3, 0)
        time.sleep(.03)
        bench.sim.plant.held_a = True
        bench.settle(.06)
    assert bench.link.status()['total'] == before + 1


def test_position_loss_has_priority_over_same_scan_exit_confirmation(bench):
    before = bench.link.status()['total']
    bench.start()
    bench.piece('B')
    bench.wait(lambda s: s['step'] == 30)
    # Physical piece has passed the junction, but feedback is lost in the
    # same sensor update that supplies the expected exit confirmation.
    bench.sim.plant.position = 2.2
    bench.sim.plant.route_b = True
    bench.sim.plant.diverter_position = 0.0
    bench.fault(6)
    assert bench.link.status()['total'] == before
