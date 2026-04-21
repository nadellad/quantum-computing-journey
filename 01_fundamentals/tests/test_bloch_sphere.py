import numpy as np
from bloch_sphere import bloch_zero, bloch_one, bloch_plus, bloch_minus, bloch_y_plus, bloch_y_minus

def test_bloch_zero():
    # |0>: north pole, amplitude [1, 0]
    state = bloch_zero()
    assert np.allclose(state.data, [1, 0])

def test_bloch_one():
    # |1>: south pole, amplitude [0, 1]
    state = bloch_one()
    assert np.allclose(state.data, [0, 1])

def test_bloch_plus():
    # |+>: +X axis, amplitude [1/√2, 1/√2]
    state = bloch_plus()
    assert np.allclose(state.data, [1/np.sqrt(2), 1/np.sqrt(2)])

def test_bloch_minus():
    # |->: -X axis, amplitude [1/√2, -1/√2]
    state = bloch_minus()
    assert np.allclose(state.data, [1/np.sqrt(2), -1/np.sqrt(2)])

def test_bloch_y_plus():
    # |i>: +Y axis, amplitude [1/√2, i/√2]
    state = bloch_y_plus()
    assert np.allclose(state.data, [1/np.sqrt(2), 1j/np.sqrt(2)])

def test_bloch_y_minus():
    # |-i>: -Y axis, amplitude [1/√2, -i/√2]
    state = bloch_y_minus()
    assert np.allclose(state.data, [1/np.sqrt(2), -1j/np.sqrt(2)])
