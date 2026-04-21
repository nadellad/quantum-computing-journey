from x_gate import apply_x_gate, apply_x_gate_twice, x_gate_on_one

def test_x_gate():
    # |0> -> |1>
    counts = apply_x_gate()
    assert '1' in counts
    assert counts.get('0', 0) == 0

def test_x_gate_twice():
    # |0> -> |1> -> |0>
    counts = apply_x_gate_twice()
    assert '0' in counts
    assert counts.get('1', 0) == 0

def test_x_gate_on_one():
    # |1> -> |0>
    counts = x_gate_on_one()
    assert '0' in counts
    assert counts.get('1', 0) == 0
