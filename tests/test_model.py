import pytest

from simulator.model import Plant


def test_queue_requires_plc_ready_and_only_one_product():
    p = Plant()
    p.enqueue('A')
    p.enqueue('B')
    p.step(.05, motor=False, diverter=False, ready=False)
    assert p.product is None
    p.step(.05, motor=False, diverter=False, ready=True)
    for _ in range(10):
        p.step(.05, motor=False, diverter=False, ready=True)
    assert p.product == 'A' and list(p.queue) == ['B'] and p.position == 0


@pytest.mark.parametrize('kind', ['A', 'B'])
@pytest.mark.parametrize('diverter', [False, True])
def test_route_follows_actuator_not_type(kind, diverter):
    p = Plant()
    p.enqueue(kind)
    seen = set()
    for _ in range(105):
        p.step(.05, motor=True, diverter=diverter, ready=True)
        sensor = p.sensors()
        if sensor[3]:
            seen.add('A')
        if sensor[4]:
            seen.add('B')
    assert seen == ({'B'} if diverter else {'A'})


def test_jam_actuator_clear_and_dt():
    p = Plant(jam_class=True, actuator_fail=True)
    p.enqueue('B')
    for _ in range(100):
        p.step(.05, motor=True, diverter=True, ready=True)
    assert p.position == .55 and p.diverter_position == 0 and p.sensors()[1] == 0
    assert not p.clear(stopped=False, motor=False)
    assert not p.clear(stopped=True, motor=True)
    assert p.clear(stopped=True, motor=False)
    assert p.sensors()[8] == 1 and not p.queue
    with pytest.raises(ValueError):
        p.step(.2, motor=True, diverter=False, ready=True)


def test_retained_piece_after_stop_and_type_validity():
    p = Plant()
    p.enqueue('B')
    p.step(.05, motor=False, diverter=False, ready=True)
    before = p.position
    for _ in range(20):
        p.step(.05, motor=False, diverter=False, ready=False)
    assert p.position == before and p.product == 'B'
    assert p.sensors()[1] == 0 and p.sensors()[2] == 1
