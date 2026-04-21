from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

# X Gate -- the quantum NOT gate
# In plain english: it just flips a qubit from |0> to |1> or vice versa.
# I think of it like a light switch -- its either on or off and X toggles it.
# This was actually the first gate I understood properly, maybe because
# it maps so directly to classical computing. Took me a while to appreciate
# why thats even interesting in quantum context (spoiler: entanglement and
# superposition make it way more powerfull than a classical NOT).

def apply_x_gate(qubit_state=0):
    # x gate flips qubit state
    qc = QuantumCircuit(1)
    qc.x(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='apply_x_gate')

    return counts

def apply_x_gate_twice(qubit_state=0):
    # applying x gate twice should return to original state
    # this clicked for me when I thought about it as X*X = I (identity matrix)
    # X is its own inverse -- same idea as flipping a switch on then off again
    qc = QuantumCircuit(1)
    qc.x(0)
    qc.x(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='apply_x_gate_twice')

    return counts

def x_gate_on_one():
    # start at |1> then apply x gate -> back to |0>
    # I kept confusing the qubit ordering in mesurements with the visual circuit direction
    # at first. the circuit reads left to right but qiskit mesurement output is reversed.
    # just something to watch out for when you're reading counts.
    qc = QuantumCircuit(1)
    qc.x(0)  # set to |1>
    qc.x(0)  # flip back to |0>
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='x_gate_on_one')

    return counts

if __name__ == "__main__":
    print("X gate: ", apply_x_gate())
    print("X gate applied twice: ", apply_x_gate_twice())
    print("X on |1>:", x_gate_on_one())
