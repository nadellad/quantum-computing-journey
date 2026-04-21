from cnot_gate import cnot_control_zero, cnot_control_one, cnot_entanglement

def test_cnot_control_zero():
    # control=|0>, target unchanged -> |00>
    counts = cnot_control_zero()
    assert '00' in counts
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0
    assert counts.get('11', 0) == 0

def test_cnot_control_one():
    # control=|1>, target flipped -> |11>
    counts = cnot_control_one()
    assert '11' in counts
    assert counts.get('00', 0) == 0
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0

def test_cnot_entanglement():
    # Bell state: only correlated outcomes |00> and |11>, should be roughly 50/50
    counts = cnot_entanglement()
    total = sum(counts.values())
    prob_00 = counts.get('00', 0) / total
    prob_11 = counts.get('11', 0) / total
    assert 0.45 <= prob_00 <= 0.55
    assert 0.45 <= prob_11 <= 0.55
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0
