# GHZ states -- entanglement extended beyond two qubits.
# In plain English: you start with one qubit in superposition, then use a chain
# of CNOT gates to "spread" that superposition to as many qubits as you want.
# The result is all qubits either all-zero or all-one, never a mix.
# What surprised me: I expected the circuit to get way more complicated as you
# add qubits, but its literally just one more CNOT per extra qubit. The simplicity
# of the construction vs the weirdness of what it produces is still kind of mind-blowing to me.
# Also didnt realize GHZ was named after three actual people until I looked it up.

from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

def ghz_state():
    # ghz state = 3+ qubit entanglement
    # always gives 000 or 111
    # named after Greenberger, Horne, Zeilinger
    # (|000> + |111>) / sqrt(2): all qubits correlated
    # this clicked for me once I realized its just the bell state pattern repeated --
    # H on qubit 0, then CNOT from qubit 0 to every other qubit. qubit 0 is like
    # the "boss" qubit that everyone else follows.
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='ghz_state')

    return counts

def ghz_state_minus():
    # (|000> - |111>) / sqrt(2): phase flipped
    # same as the basic ghz but with Z applied to qubit 0 at the end.
    # took me a while to get why we apply Z *after* the CNOTs and not before --
    # if you do it before, Z and H together become a different rotation entirely.
    # order of operations really matters here, i had to draw the matrix out to convince myself.
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.z(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='ghz_state_minus')

    return counts

def ghz_state_4():
    # (|0000> + |1111>) / sqrt(2): 4-qubit GHZ
    # my understanding: every new qubit just needs one CNOT from qubit 0.
    # the entanglement "fans out" from qubit 0 like spokes on a wheel.
    qc = QuantumCircuit(4)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.cx(0, 3)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='ghz_state_4')

    return counts

def ghz_state_5():
    # (|00000> + |11111>) / sqrt(2): 5-qubit GHZ
    # I ran this and was genuinely suprised it still only ever gives 00000 or 11111.
    # even with 5 qubits, theres no partial correlation -- its all or nothing.
    # that feels almost impossible but thats quantum for you.
    qc = QuantumCircuit(5)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.cx(0, 3)
    qc.cx(0, 4)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='ghz_state_5')

    return counts

if __name__ == "__main__":
    print("GHZ state:", ghz_state())
    print("GHZ state (-):", ghz_state_minus())
    print("GHZ 4-qubit:", ghz_state_4())
    print("GHZ 5-qubit:", ghz_state_5())
