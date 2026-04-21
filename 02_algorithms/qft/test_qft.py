import numpy as np
from qft import qft_on_zero, qft_on_one, qft_round_trip, qft_reference

def test_qft_on_zero():
    # QFT on |000> produces uniform superposition: all amplitudes equal 1/sqrt(8)
    state = qft_on_zero(3)
    expected = 1 / np.sqrt(8)
    assert np.allclose(np.abs(state.data), expected)

def test_qft_on_one():
    # QFT on |001>: all amplitudes equal magnitude 1/sqrt(8), phases vary
    state = qft_on_one(3)
    expected = 1 / np.sqrt(8)
    assert np.allclose(np.abs(state.data), expected)

def test_qft_round_trip():
    # QFT followed by inverse QFT returns to the original state
    state_rt = qft_round_trip(3)
    state_ref = qft_reference(3)
    assert np.allclose(state_rt.data, state_ref.data)

def test_qft_on_zero_phases():
    # QFT on |000>: all phases are zero (real-valued amplitudes)
    state = qft_on_zero(3)
    assert np.allclose(state.data.imag, 0)

def test_qft_on_one_phases():
    # QFT on |001>: phases are k/8 for k in 0..7, i.e. e^(2*pi*i*k/8)
    state = qft_on_one(3)
    n = 3
    expected = np.array([
        np.exp(2j * np.pi * k / 2**n) / np.sqrt(2**n)
        for k in range(2**n)
    ])
    assert np.allclose(state.data, expected)
