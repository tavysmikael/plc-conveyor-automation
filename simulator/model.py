"""Deterministic geometry and actuator physics, independent of Modbus/PLC logic."""
from collections import deque
from dataclasses import dataclass, field
from typing import Deque, Optional


@dataclass
class Plant:
    speed: float = 0.5
    travel: float = 0.25
    queue: Deque[str] = field(default_factory=deque)
    product: Optional[str] = None
    position: float = 0.0
    diverter_position: float = 0.0
    route_b: Optional[bool] = None
    heartbeat: int = 0
    jam_class: bool = False
    jam_exit: bool = False
    actuator_fail: bool = False
    estop: bool = False
    wrong_exit: bool = False
    hold_exit: bool = False
    held_a: bool = False
    held_b: bool = False

    def enqueue(self, kind):
        if kind not in ('A', 'B'):
            raise ValueError('Product must be A or B')
        if len(self.queue) >= 100:
            raise ValueError('Simulation queue full (100)')
        self.queue.append(kind)

    def clear(self, *, stopped, motor):
        if not stopped or motor:
            return False
        self.product = None
        self.queue.clear()
        self.position = 0.0
        self.route_b = None
        self.held_a = self.held_b = False
        return True

    def step(self, dt, *, motor, diverter, ready):
        if not 0 < dt <= 0.1:
            raise ValueError('dt must be in (0, 0.1] to preserve sensor windows')
        self.heartbeat = (self.heartbeat + 1) % 65536
        if not self.actuator_fail:
            delta = dt / self.travel
            self.diverter_position = min(1.0, self.diverter_position + delta) if diverter else max(0.0, self.diverter_position - delta)
        # The PLC advertises Ready only after it has verified release and home.
        if self.product is None and self.queue and ready and not self.estop:
            self.product = self.queue.popleft()
            self.position = 0.0
            self.route_b = None
        if self.product is not None and motor:
            limit = 0.55 if self.jam_class else 1.8 if self.jam_exit else 2.6
            self.position = min(limit, self.position + self.speed * dt)
            if self.position >= 1.65 and self.route_b is None:
                # A physical junction follows actual actuator position, never type.
                self.route_b = self.diverter_position >= 0.95
            if 2.2 <= self.position <= 2.4 and self.hold_exit:
                actual_b = bool(self.route_b) != self.wrong_exit
                self.held_b |= actual_b
                self.held_a |= not actual_b
            if self.position >= 2.55:
                self.product = None

    def sensors(self):
        present = self.product is not None
        at_exit = present and 2.2 <= self.position <= 2.4
        actual_b = bool(self.route_b) != self.wrong_exit
        return [int(present and self.position <= 0.12),
                int(present and 0.9 <= self.position <= 1.1),
                int(self.product == 'B'),
                int((at_exit and not actual_b) or self.held_a),
                int((at_exit and actual_b) or self.held_b),
                int(self.diverter_position >= 0.999),
                int(self.diverter_position <= 0.001),
                int(self.estop), int(not present), self.heartbeat]
