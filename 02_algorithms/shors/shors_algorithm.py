# Shor's Algorithm — my notes
# ok so this one blew my mind a little. the basic idea is: to factor a big number N,
# you dont need to try every divisor. instead you find the "period" of the function
# f(x) = a^x mod N, and then use that period to compute the factors with GCD.
# the quantum part is quantum phase estimation (QPE) which finds that period exponentially
# faster than any classical approach. what surprised me was how much of the algorithm
# is actually classical — only the period-finding step uses a quantum circuit.
# took me a while to get why we need continued fractions to extract the period from
# the mesurement results. the phase you get is a fraction r/2^n and you have to
# "un-round" it back to the actual denominator r. thats what Fraction.limit_denominator does.
# I kept confusing the counting register with the target register for ages.

from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import QFTGate
from qiskit_aer import AerSimulator
from math import gcd
from fractions import Fraction
from utils.quantum_helpers import draw_circuit

def c_amod15(a, power):
    """Controlled-U^power gate: implements a^power * x mod 15"""
    # hardcoding for mod 15 only — this is the part thats specific to N=15.
    # in a general Shor's implementation you'd need a proper modular exponentiation circuit.
    # the swap sequences here encode multiplication by a (mod 15) as permutations on 4 qubits.
    # I found this pretty hard to verify by hand — had to trust the math and check numerically.
    if a not in [2, 7, 8, 11, 13]:
        raise ValueError("a must be one of 2, 7, 8, 11, 13")
    U = QuantumCircuit(4)
    for _ in range(power):
        if a in [2, 13]:
            U.swap(0, 1)
            U.swap(1, 2)
            U.swap(2, 3)
        if a in [7, 8]:
            U.swap(2, 3)
            U.swap(1, 2)
            U.swap(0, 1)
        if a in [11, 13]:
            for q in range(4):
                U.x(q)
    gate = U.to_gate()
    gate.name = f"{a}^{power} mod 15"
    return gate.control(1)

def period_finding_circuit(a, n_count=8):
    """QPE circuit: counting register + 4 target qubits for mod 15 arithmetic"""
    qc = QuantumCircuit(n_count + 4, n_count)
    qc.x(n_count)               # target register initialized to |1>
    qc.h(range(n_count))        # superposition on counting register
    for i in range(n_count):    # controlled-U^(2^i) for each counting qubit
        qc.append(c_amod15(a, 2 ** i), [i] + list(range(n_count, n_count + 4)))
    qc.append(QFTGate(n_count).inverse(), range(n_count))
    # inverse QFT at the end is what converts phase info into a measurable integer — this clicked
    # when I thought of it as: the circuit builds up a phase kickback, and inverse QFT decodes it
    qc.measure(range(n_count), range(n_count))
    return qc

def extract_period(counts, n_count=8):
    """Use continued fractions to extract period from QPE measurements"""
    for measured, _ in sorted(counts.items(), key=lambda x: -x[1]):
        measured_int = int(measured, 2)
        if measured_int == 0:
            continue
        phase = measured_int / (2 ** n_count)
        r = Fraction(phase).limit_denominator(15).denominator
        if r > 1:
            return r
    return None

def shors_factor(N=15, a=7, retries=5):
    """Factor N using Shor's algorithm with base a"""
    assert gcd(a, N) == 1, "a and N must be coprime"

    qc = period_finding_circuit(a)
    draw_circuit(qc, title=f'shors_N{N}_a{a}')
    simulator = AerSimulator()
    qc_compiled = transpile(qc, simulator)

    for _ in range(retries):
        counts = simulator.run(qc_compiled, shots=1024).result().get_counts()
        r = extract_period(counts)
        if r is None or r % 2 != 0:
            continue

        factor1 = gcd(a ** (r // 2) - 1, N)
        factor2 = gcd(a ** (r // 2) + 1, N)

        if factor1 in (1, N) or factor2 in (1, N):
            continue

        return factor1, factor2

    return None, None

if __name__ == "__main__":
    print("Factoring 15 (a=7):", shors_factor(15, 7))
    print("Factoring 15 (a=2):", shors_factor(15, 2))
    print("Factoring 15 (a=11):", shors_factor(15, 11))
