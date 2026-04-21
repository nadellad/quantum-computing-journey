from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

# CNOT Gate -- the two-qubit gate that makes entanglement possible
# CNOT = Controlled-NOT. The control qubit decides whether the target gets flipped.
# On its own thats not that exciting, but combine it with H and you get Bell states --
# genuine quantum entanglement. Thats the moment this course started feeling real to me.
# I kept confusing which qubit is the control vs target in qiskit's cx(control, target)
# call -- its easy to mix up, especially when you're reading circuit diagrams that
# go right to left sometimes. just gotta be careful with the argument order.

def cnot_control_zero():
    # cnot gate flips target when control is 1
    # control and target are initial states
    # control=|0>, target=|0> -> no flip, target stays |0>
    qc = QuantumCircuit(2)
    qc.cx(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='cnot_control_zero')

    return counts

def cnot_control_one():
    # control=|1>, target=|0> -> target flips to |1>
    # this is the straightforward case -- control is definitely |1> so the flip always happens.
    # boring on its own but its the building block I needed to understand before tackling entanglement.
    qc = QuantumCircuit(2)
    qc.x(0)  # set control to |1>
    qc.cx(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='cnot_control_one')

    return counts

def cnot_entanglement():
    # H on control then CNOT creates Bell state: (|00> + |11>) / sqrt(2)
    # this is the one that blew my mind. after H, the control is in superposition,
    # so the CNOT "spreads" that superposition to both qubits together.
    # you cant describe the two qubits independantly anymore -- thats entanglement.
    # the output is always |00> or |11>, never |01> or |10>. running this
    # many times and seeing that pattern was when entanglement finally clicked for me.
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='cnot_entanglement')

    return counts

if __name__ == "__main__":
    print("CNOT control=|0>:", cnot_control_zero())
    print("CNOT control=|1>:", cnot_control_one())
    print("CNOT entanglement (Bell state):", cnot_entanglement())
