from ghz_state import ghz_state, ghz_state_minus, ghz_state_4, ghz_state_5

def test_ghz_state():
    # only 000 and 111, roughly 50/50
    counts = ghz_state()
    total = sum(counts.values())
    prob_000 = counts.get('000', 0) / total
    prob_111 = counts.get('111', 0) / total
    assert 0.45 <= prob_000 <= 0.55
    assert 0.45 <= prob_111 <= 0.55
    assert counts.get('001', 0) == 0
    assert counts.get('010', 0) == 0
    assert counts.get('011', 0) == 0
    assert counts.get('100', 0) == 0
    assert counts.get('101', 0) == 0
    assert counts.get('110', 0) == 0

def test_ghz_state_4():
    # only 0000 and 1111, roughly 50/50
    counts = ghz_state_4()
    total = sum(counts.values())
    prob_0000 = counts.get('0000', 0) / total
    prob_1111 = counts.get('1111', 0) / total
    assert 0.45 <= prob_0000 <= 0.55
    assert 0.45 <= prob_1111 <= 0.55
    assert sum(v for k, v in counts.items() if k not in ('0000', '1111')) == 0

def test_ghz_state_5():
    # only 00000 and 11111, roughly 50/50
    counts = ghz_state_5()
    total = sum(counts.values())
    prob_00000 = counts.get('00000', 0) / total
    prob_11111 = counts.get('11111', 0) / total
    assert 0.45 <= prob_00000 <= 0.55
    assert 0.45 <= prob_11111 <= 0.55
    assert sum(v for k, v in counts.items() if k not in ('00000', '11111')) == 0

def test_ghz_state_minus():
    # same distribution as ghz_state, phase difference not measurable
    counts = ghz_state_minus()
    total = sum(counts.values())
    prob_000 = counts.get('000', 0) / total
    prob_111 = counts.get('111', 0) / total
    assert 0.45 <= prob_000 <= 0.55
    assert 0.45 <= prob_111 <= 0.55
    assert counts.get('001', 0) == 0
    assert counts.get('010', 0) == 0
    assert counts.get('011', 0) == 0
    assert counts.get('100', 0) == 0
    assert counts.get('101', 0) == 0
    assert counts.get('110', 0) == 0
