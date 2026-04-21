from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

def oracle(qc, target):
    # the oracle marks the target state by flipping its phase from +1 to -1.
    # all other states are left unchanged.
    #
    # how it works:
    #   step 1 — for every bit in target that is '0', apply X to that qubit.
    #            this temporarily turns the target into |111...1> so the
    #            multi-controlled gate can fire on it regardless of the actual target.
    #   step 2 — H + MCX + H on the last qubit = multi-controlled Z.
    #            this flips the phase of |111...1> only (all controls must be 1).
    #   step 3 — apply the same X gates again to undo step 1, restoring
    #            all qubits to their original basis.
    #
    # result: only the target state picks up a -1 phase. measurement
    # probabilities are unchanged — the phase difference is invisible until
    # the diffusion step amplifies it.
    n = len(target)
    # step 1: flip 0-bits so target looks like |111...1>
    # reversed(target) aligns string index with qubit index (Qiskit is little-endian)
    for i, bit in enumerate(reversed(target)):
        if bit == '0':
            qc.x(i)
    # step 2: multi-controlled Z via H + MCX + H
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)
    qc.h(n - 1)
    # step 3: undo the flips from step 1
    for i, bit in enumerate(reversed(target)):
        if bit == '0':
            qc.x(i)

def diffusion(qc, n):
    # the diffusion operator amplifies the marked state by reflecting all
    # amplitudes around their average value.
    #
    # intuition: after the oracle, the target amplitude is negative while
    # all others are positive. the average is slightly below the equal value.
    # reflecting about the average boosts the target and suppresses the rest.
    #
    # circuit: H -> X -> multi-controlled Z -> X -> H
    #   H transforms from computational basis to superposition basis
    #   X + multi-controlled Z + X applies a phase flip to |000...0> in that basis
    #   H transforms back
    # this is identical in structure to the oracle, but targeting |000...0>
    # instead of the search target.
    qc.h(range(n))      # change to superposition basis
    qc.x(range(n))      # flip so |000...0> becomes |111...1>
    qc.h(n - 1)
    qc.mcx(list(range(n - 1)), n - 1)   # phase flip |111...1> = phase flip |000...0> in original basis
    qc.h(n - 1)
    qc.x(range(n))      # undo the flip
    qc.h(range(n))      # change back to computational basis

def grover_2qubit(target='11'):
    # 2 qubits = 4 possible states: |00>, |01>, |10>, |11>
    # 1 iteration is exact: pi/4 * sqrt(4) = 1.0
    # after 1 oracle + diffusion, target amplitude reaches 1.0 (100% probability)
    n = 2
    qc = QuantumCircuit(n)
    qc.h(range(n))          # equal superposition of all 4 states
    oracle(qc, target)      # mark the target with a phase flip
    diffusion(qc, n)        # amplify the marked state
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title=f'grover_2qubit_{target}')

    return counts

def grover_3qubit(target='101'):
    # 3 qubits = 8 possible states
    # 2 iterations is near-optimal: pi/4 * sqrt(8) ≈ 2.2, so 2 gives ~94%
    # each iteration = oracle (mark) + diffusion (amplify)
    n = 3
    qc = QuantumCircuit(n)
    qc.h(range(n))          # equal superposition of all 8 states
    for _ in range(2):
        oracle(qc, target)  # mark the target
        diffusion(qc, n)    # amplify — each round boosts target closer to 1.0
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title=f'grover_3qubit_{target}')

    return counts

if __name__ == "__main__":
    print("Grover 2-qubit, target=11:", grover_2qubit('11'))
    print("Grover 2-qubit, target=00:", grover_2qubit('00'))
    print("Grover 3-qubit, target=101:", grover_3qubit('101'))
    print("Grover 3-qubit, target=110:", grover_3qubit('110'))
