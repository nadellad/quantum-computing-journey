# Quantum Fourier Transform — my notes
# QFT is basically the quantum version of the discrete Fourier transform (DFT),
# but it acts on amplitudes of a quantum state rather than a list of numbers.
# what surprised me: classically FFT is O(n log n), but QFT is O(n^2) gates — it doesnt
# magically speed up every Fourier computation. the speedup only kicks in when its used
# as a subroutine inside something else (like Shor's). that distinction took me ages to appreciate.
# the thing I kept getting confused about was the bit ordering. the QFT outputs the Fourier
# coefficients in reversed bit order, which is why you need the SWAP layer at the end.
# honestly I wasnt sure why the controlled-phase gates had that 2*pi/2^(i-j+1) angle until I
# worked through a 2-qubit example by hand. each CP gate adds a relative phase that accumulates
# the correct Fourier frequency. begining to understand it properly now.

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
import numpy as np
from utils.quantum_helpers import run_circuit, draw_circuit

def qft(n):
    """Build an n-qubit QFT circuit"""
    qc = QuantumCircuit(n)
    for i in range(n - 1, -1, -1):
        qc.h(i)
        for j in range(i - 1, -1, -1):
            qc.cp(2 * np.pi / (2 ** (i - j + 1)), j, i)
    # swap qubits to match standard bit ordering
    # I originally skipped this step and was getting wrong results — the output was correct
    # but mirrored. the swaps are crucial if you want the output to line up with the DFT convention.
    for i in range(n // 2):
        qc.swap(i, n - i - 1)
    return qc

def qft_inverse(n):
    """Build an n-qubit inverse QFT circuit"""
    return qft(n).inverse()

def qft_on_zero(n=3):
    # QFT on |000>: produces equal superposition like H on each qubit
    # this one makes sense intuitively — zero frequency has equal contribution everywhere
    qc = QuantumCircuit(n)
    qc.compose(qft(n), inplace=True)
    state = Statevector(qc)
    draw_circuit(qc, title=f'qft_on_zero_{n}')
    return state

def qft_on_one(n=3):
    # QFT on |001>: phases encode position in Fourier basis
    qc = QuantumCircuit(n)
    qc.x(0)
    qc.compose(qft(n), inplace=True)
    state = Statevector(qc)
    draw_circuit(qc, title=f'qft_on_one_{n}')
    return state

def qft_round_trip(n=3):
    # QFT then inverse QFT returns to original state — nice sanity check, this is how
    # I first verified my implementation was actually unitary and not silently broken
    qc = QuantumCircuit(n)
    qc.h(0)
    qc.x(1)
    qc.compose(qft(n), inplace=True)
    qc.compose(qft_inverse(n), inplace=True)
    state = Statevector(qc)
    draw_circuit(qc, title=f'qft_round_trip_{n}')
    return state

def qft_reference(n=3):
    # reference state: H on q0, X on q1, no QFT (for round trip comparison)
    qc = QuantumCircuit(n)
    qc.h(0)
    qc.x(1)
    return Statevector(qc)

if __name__ == "__main__":
    n = 3
    state_zero = qft_on_zero(n)
    print(f"QFT on |000> ({n} qubits):", np.round(state_zero.data, 3))

    state_one = qft_on_one(n)
    print(f"QFT on |001> ({n} qubits):", np.round(state_one.data, 3))

    state_rt = qft_round_trip(n)
    state_ref = qft_reference(n)
    print("Round trip matches original:", np.allclose(state_rt.data, state_ref.data))
