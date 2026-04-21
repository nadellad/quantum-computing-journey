from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

# Hadamard (H) Gate -- the superposition maker
# This is probably the most important gate to understand early on.
# It takes a definite state (|0> or |1>) and puts it into a 50/50 superposition.
# My understanding: its like asking a coin to be both heads and tails at the
# same time until you look at it. The "looking" is the measurment that collapses it.
# Took me forever to stop thinking of superposition as just randomness --
# theres real structure there (the phase) that doesnt show up in raw counts.

def apply_h_gate():
    # h gate puts qubit into superposition: |0> -> |0> + |1> (equal probability)
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='apply_h_gate')

    return counts

def apply_h_gate_twice():
    # h gate applied twice returns to original state
    # H*H = I, same self-inverse property as X. this is one of those things
    # that seems obvious in hindsight but I wasnt sure about until I ran it.
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.h(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='apply_h_gate_twice')

    return counts

def h_gate_on_one():
    # |1> -> |0> - |1> (equal probability, different phase)
    # the minus sign here is the part that tripped me up for a while.
    # measurements still show 50/50 just like H on |0>, so you cant
    # distingish the two states by measuring in the Z basis alone.
    # this clicked when I finally understood that phase is "hidden" until
    # you rotate into a different basis before measuring.
    qc = QuantumCircuit(1)
    qc.x(0)  # set to |1>
    qc.h(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='h_gate_on_one')

    return counts

if __name__ == "__main__":
    print("H gate: ", apply_h_gate())
    print("H gate applied twice: ", apply_h_gate_twice())
    print("H on |1>:", h_gate_on_one())
