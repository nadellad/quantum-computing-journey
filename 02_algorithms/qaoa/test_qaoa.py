import numpy as np
from qaoa import qaoa_triangle, qaoa_square, compute_cost

def test_qaoa_triangle_cut():
    # triangle max cut is 2, QAOA should find it
    np.random.seed(42)
    _, cut, _ = qaoa_triangle()
    assert cut == 2

def test_qaoa_triangle_avg():
    # average cut should be close to optimal (2.0) for p=1
    np.random.seed(42)
    _, _, avg = qaoa_triangle()
    assert avg >= 1.8

def test_qaoa_square_cut():
    # square max cut is 4, QAOA with p=2 should find it
    np.random.seed(42)
    _, cut, _ = qaoa_square()
    assert cut == 4

def test_qaoa_square_avg():
    # average cut should be well above random (2.0) for p=2
    np.random.seed(42)
    _, _, avg = qaoa_square()
    assert avg >= 3.0

def test_compute_cost_triangle():
    edges = [(0, 1), (1, 2), (0, 2)]
    assert compute_cost('011', edges) == 2
    assert compute_cost('101', edges) == 2
    assert compute_cost('110', edges) == 2
    assert compute_cost('000', edges) == 0
    assert compute_cost('111', edges) == 0

def test_compute_cost_square():
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    assert compute_cost('1010', edges) == 4
    assert compute_cost('0101', edges) == 4
    assert compute_cost('0000', edges) == 0
