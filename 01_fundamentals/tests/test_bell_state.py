from bell_state import phi_plus, phi_minus, psi_plus, psi_minus

def test_phi_plus():
    # |Φ+>: only 00 and 11, roughly 50/50
    counts = phi_plus()
    total = sum(counts.values())
    prob_00 = counts.get('00', 0) / total
    prob_11 = counts.get('11', 0) / total
    assert 0.45 <= prob_00 <= 0.55
    assert 0.45 <= prob_11 <= 0.55
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0

def test_phi_minus():
    # |Φ->: only 00 and 11, roughly 50/50
    counts = phi_minus()
    total = sum(counts.values())
    prob_00 = counts.get('00', 0) / total
    prob_11 = counts.get('11', 0) / total
    assert 0.45 <= prob_00 <= 0.55
    assert 0.45 <= prob_11 <= 0.55
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0

def test_psi_plus():
    # |Ψ+>: only 01 and 10, roughly 50/50
    counts = psi_plus()
    total = sum(counts.values())
    prob_01 = counts.get('01', 0) / total
    prob_10 = counts.get('10', 0) / total
    assert 0.45 <= prob_01 <= 0.55
    assert 0.45 <= prob_10 <= 0.55
    assert counts.get('00', 0) == 0
    assert counts.get('11', 0) == 0

def test_psi_minus():
    # |Ψ->: only 01 and 10, roughly 50/50
    counts = psi_minus()
    total = sum(counts.values())
    prob_01 = counts.get('01', 0) / total
    prob_10 = counts.get('10', 0) / total
    assert 0.45 <= prob_01 <= 0.55
    assert 0.45 <= prob_10 <= 0.55
    assert counts.get('00', 0) == 0
    assert counts.get('11', 0) == 0
