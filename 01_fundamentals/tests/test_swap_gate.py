from swap_gate import swap_zero_one, swap_one_zero, swap_same_state, swap_superposition

def test_swap_zero_one():
    # |01> -> |10>
    counts = swap_zero_one()
    assert '10' in counts
    assert counts.get('00', 0) == 0
    assert counts.get('01', 0) == 0
    assert counts.get('11', 0) == 0

def test_swap_one_zero():
    # |10> -> |01>
    counts = swap_one_zero()
    assert '01' in counts
    assert counts.get('00', 0) == 0
    assert counts.get('10', 0) == 0
    assert counts.get('11', 0) == 0

def test_swap_same_state():
    # |00> -> |00>, no effect
    counts = swap_same_state()
    assert '00' in counts
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0
    assert counts.get('11', 0) == 0

def test_swap_superposition():
    # superposition moves from q0 to q1, should be roughly 50/50 on q1
    counts = swap_superposition()
    total = sum(counts.values())
    prob_00 = counts.get('00', 0) / total
    prob_10 = counts.get('10', 0) / total
    assert 0.45 <= prob_00 <= 0.55
    assert 0.45 <= prob_10 <= 0.55
    assert counts.get('01', 0) == 0
    assert counts.get('11', 0) == 0
