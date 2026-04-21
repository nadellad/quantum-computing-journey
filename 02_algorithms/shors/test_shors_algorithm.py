from shors_algorithm import shors_factor

def test_shors_factor_a7():
    # a=7, N=15: period=4, factors are 3 and 5
    factor1, factor2 = shors_factor(15, 7)
    assert set([factor1, factor2]) == {3, 5}

def test_shors_factor_a2():
    # a=2, N=15: period=4, factors are 3 and 5
    factor1, factor2 = shors_factor(15, 2)
    assert set([factor1, factor2]) == {3, 5}

def test_shors_factor_a11():
    # a=11, N=15: period=2, factors are 3 and 5
    factor1, factor2 = shors_factor(15, 11)
    assert set([factor1, factor2]) == {3, 5}
