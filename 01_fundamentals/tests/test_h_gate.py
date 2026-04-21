from h_gate import apply_h_gate, apply_h_gate_twice, h_gate_on_one

def test_h_gate():
    # |0> -> superposition, should be roughly 50/50
    counts = apply_h_gate()
    total = sum(counts.values())
    prob_0 = counts.get('0', 0) / total
    prob_1 = counts.get('1', 0) / total
    assert 0.45 <= prob_0 <= 0.55
    assert 0.45 <= prob_1 <= 0.55

def test_h_gate_twice():
    # H applied twice returns to |0>
    counts = apply_h_gate_twice()
    assert '0' in counts
    assert counts.get('1', 0) == 0

def test_h_gate_on_one():
    # |1> -> superposition, should be roughly 50/50
    counts = h_gate_on_one()
    total = sum(counts.values())
    prob_0 = counts.get('0', 0) / total
    prob_1 = counts.get('1', 0) / total
    assert 0.45 <= prob_0 <= 0.55
    assert 0.45 <= prob_1 <= 0.55
