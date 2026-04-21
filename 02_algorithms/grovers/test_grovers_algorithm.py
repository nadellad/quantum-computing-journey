from grovers_algorithm import grover_2qubit, grover_3qubit

def test_grover_2qubit_11():
    # 1 iteration is exact for 4 states, target must appear 100%
    counts = grover_2qubit('11')
    assert counts.get('11', 0) == 1000
    assert counts.get('00', 0) == 0
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0

def test_grover_2qubit_00():
    counts = grover_2qubit('00')
    assert counts.get('00', 0) == 1000
    assert counts.get('01', 0) == 0
    assert counts.get('10', 0) == 0
    assert counts.get('11', 0) == 0

def test_grover_3qubit_101():
    # 2 iterations gives ~94% for 8 states
    counts = grover_3qubit('101')
    total = sum(counts.values())
    prob_target = counts.get('101', 0) / total
    assert prob_target >= 0.85

def test_grover_3qubit_110():
    counts = grover_3qubit('110')
    total = sum(counts.values())
    prob_target = counts.get('110', 0) / total
    assert prob_target >= 0.85
