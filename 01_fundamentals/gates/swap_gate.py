from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

# SWAP Gate -- exactly what it sounds like, but with a quantum twist
# Exchanges the states of two qubits. Seems simple, but it works on superpositions too --
# thats the interesting part. If q0 is in superposition and q1 isnt, after SWAP
# q1 is in superposition and q0 is in the ground state. the quantum-ness travels with the state.
# I also learned that SWAP can be decomposed into 3 CNOT gates, which is useful
# on hardware where native connectivity is limited. didnt fully apreciate why that mattered
# until I started reading about transpilation and qubit topology.

def swap_zero_one():
    # |01> -> |10>: swaps qubit states
    qc = QuantumCircuit(2)
    qc.x(0)  # set q0=|1>, q1=|0>
    qc.swap(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='swap_zero_one')

    return counts

def swap_one_zero():
    # |10> -> |01>: swaps qubit states
    # the symettry with swap_zero_one is reassuring -- SWAP is also self-inverse,
    # doing it twice gets you back to where you started, same as X and H.
    qc = QuantumCircuit(2)
    qc.x(1)  # set q0=|0>, q1=|1>
    qc.swap(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='swap_one_zero')

    return counts

def swap_same_state():
    # |00> -> |00>: swapping identical states has no effect
    # trivial case but good for sanity checking. if both qubits are the same,
    # swapping is a no-op. I use this kind of test to make sure my circuit
    # wiring is correct before moving on to the interesting cases.
    qc = QuantumCircuit(2)
    qc.swap(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='swap_same_state')

    return counts

def swap_superposition():
    # H on q0 then swap: superposition moves to q1
    # this is the case that made SWAP feel genuinely quantum to me.
    # the superposition isnt destroyed -- it just migrates to q1.
    # the measurment distribution on q1 should look just like if we had
    # applied H directly to q1. cool to see that confirmed experimentally.
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.swap(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='swap_superposition')

    return counts

if __name__ == "__main__":
    print("SWAP |01> -> |10>:", swap_zero_one())
    print("SWAP |10> -> |01>:", swap_one_zero())
    print("SWAP |00> -> |00>:", swap_same_state())
    print("SWAP superposition:", swap_superposition())
