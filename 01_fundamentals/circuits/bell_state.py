# Bell states -- the four maximally entangled two-qubit states.
# My plain-English summary: you put one qubit into superposition with H,
# then "share" that superposition with a second qubit using CNOT. The result
# is two qubits that are perfectly correlated no matter how far apart they are.
# What surprised me: I kept thinking the Z gate actually flips which outcomes
# you get, but its really about flipping the relative phase, not the probability.
# Took me an embarrasingly long time to see why |Φ-> and |Φ+> look identical
# in measurement histograms -- the phase difference is invisible without
# interference. That was a big "ohhhh" moment.

from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

def phi_plus():
    # |Φ+> = (|00> + |11>) / sqrt(2)
    # this clicked when I drew it out: H puts qubit 0 into |+>, then CNOT
    # copies that superposition onto qubit 1. Both qubits end up correlated --
    # measure one as 0 and the other is guaranteed 0, same for 1.
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='phi_plus')

    return counts

def phi_minus():
    # |Φ-> = (|00> - |11>) / sqrt(2)
    # the Z at the end flips the phase of |1> on qubit 0, turning the + into -.
    # I kept confusing this with an X gate for the longest time -- X flips the
    # bit, Z flips the phase. theyre completely different things, dont mix them up.
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.z(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='phi_minus')

    return counts

def psi_plus():
    # |Ψ+> = (|01> + |10>) / sqrt(2)
    # the X on qubit 1 after the CNOT flips which outcomes are correlated --
    # now measuring 0 on qubit 0 means qubit 1 is 1, and vice versa.
    # my understanding is this is the "anti-correlated" bell state compared to phi_plus.
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.x(1)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='psi_plus')

    return counts

def psi_minus():
    # |Ψ-> = (|01> - |10>) / sqrt(2)
    # anti-correlated AND phase-flipped. I had to run this a few times before
    # I trusted the mesurement counts would still look the same as psi_plus --
    # they do, because the minus sign is a global relative phase, invisible to measurement.
    # what makes this state special is its the only bell state with a minus sign
    # that also has anti-correlated outcomes.
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.x(1)
    qc.z(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='psi_minus')

    return counts

if __name__ == "__main__":
    print("|Φ+>:", phi_plus())
    print("|Φ->:", phi_minus())
    print("|Ψ+>:", psi_plus())
    print("|Ψ->:", psi_minus())
