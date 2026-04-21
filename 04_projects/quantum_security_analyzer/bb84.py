from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
import numpy as np

# BB84 Quantum Key Distribution Protocol
# invented by Charles Bennett and Gilles Brassard in 1984 (hence BB84)
#
# this was the first thing that made quantum cryptography click for me —
# the idea that you can detect an eavesdropper using the laws of physics
# rather than computational hardness. no algorithm can break it, because
# measuring a qubit disturbs it. thats just how quantum mechanics works.
#
# how the protocol works:
#   1. Alice generates random bits and random bases (Z or X)
#   2. Alice encodes each bit into a qubit using her chosen basis
#   3. Bob measures each qubit using his own random bases
#   4. Alice and Bob publicly compare which bases they used (not the bits!)
#   5. they keep only the bits where both used the same basis -> sifted key
#   6. they sacrifice a small sample of the sifted key to check for eavesdropping
#   7. if no errors found, the remaining bits are the secret key
#
# the clever part: if Eve intercepts and measures, she has a 50% chance of
# picking the wrong basis. when she does, she disturbs the qubit and Bob
# gets the wrong bit ~25% of the time. that error rate is the detection signal.

simulator = AerSimulator()

def encode_bit(bit, basis):
    # two bases: Z (computational) and X (Hadamard)
    # Z basis: |0> = bit 0, |1> = bit 1  — the standard basis
    # X basis: |+> = bit 0, |-> = bit 1  — rotated 45 degrees on the Bloch sphere
    #
    # took me a while to understand why two bases are needed —
    # if Alice always used Z, Eve could measure in Z too and never get caught
    qc = QuantumCircuit(1, 1)
    if bit == 1:
        qc.x(0)         # flip to |1>
    if basis == 1:
        qc.h(0)         # rotate into X basis
    return qc

def measure_qubit(qc, basis):
    # to measure in X basis, rotate back to Z first then measure
    # H is its own inverse so H->measure->H is equivalent to measuring in X basis
    if basis == 1:
        qc.h(0)
    qc.measure(0, 0)
    result = simulator.run(qc, shots=1).result().get_counts()
    return int(list(result.keys())[0])

def alice_prepare(n_bits, seed=None):
    # Alice picks random bits (what she wants to send) and
    # random bases (how she encodes them). Bob doesnt know either.
    rng = np.random.default_rng(seed)
    bits  = rng.integers(0, 2, n_bits).tolist()
    bases = rng.integers(0, 2, n_bits).tolist()
    return bits, bases

def bob_measure(alice_bits, alice_bases, seed=None):
    # Bob independently picks random bases — he has no idea what Alice used
    # when his basis matches Alice's, he always gets the right bit
    # when it doesn't, his measurment is essentially random (50/50)
    rng = np.random.default_rng(seed)
    bob_bases = rng.integers(0, 2, len(alice_bits)).tolist()
    bob_bits  = []
    for bit, a_basis, b_basis in zip(alice_bits, alice_bases, bob_bases):
        qc = encode_bit(bit, a_basis)
        measured = measure_qubit(qc, b_basis)
        bob_bits.append(measured)
    return bob_bits, bob_bases

def sift_key(alice_bits, bob_bits, alice_bases, bob_bases):
    # basis reconciliation — Alice and Bob announce their bases over a public channel
    # they discard all bits where they used different bases
    # on average ~50% of bits survive this step
    sifted_alice, sifted_bob = [], []
    for i, (ab, bb) in enumerate(zip(alice_bases, bob_bases)):
        if ab == bb:
            sifted_alice.append(alice_bits[i])
            sifted_bob.append(bob_bits[i])
    return sifted_alice, sifted_bob

def check_eavesdropping(sifted_alice, sifted_bob, sample_size=10):
    # Alice and Bob publicly compare a sample of their sifted bits
    # if no eavesdropper: these bits should match perfectly (error_rate = 0)
    # if Eve intercepted: ~25% of sample bits will be wrong
    #
    # these sacrificed bits are thrown away after checking — they're now public
    # the remaining bits become the actual secret key
    n = min(sample_size, len(sifted_alice))
    errors = sum(a != b for a, b in zip(sifted_alice[:n], sifted_bob[:n]))
    error_rate = errors / n if n > 0 else 0
    return error_rate, sifted_alice[n:], sifted_bob[n:]

def simulate_eavesdropper(alice_bits, alice_bases):
    # Eve's attack: intercept each qubit, measure it, then re-send a new qubit
    # she has to guess the basis — 50% chance of guessing wrong
    # when she guesses wrong, she collapses the qubit into the wrong state
    # and Bob receives garbage even when his basis matches Alice's
    #
    # this is what I find beautiful about BB84 — Eve cant avoid leaving fingerprints
    # its not about computational difficulty, its about physics
    rng = np.random.default_rng(99)
    eve_bases = rng.integers(0, 2, len(alice_bits)).tolist()
    eve_bits  = []
    for bit, a_basis, e_basis in zip(alice_bits, alice_bases, eve_bases):
        qc = encode_bit(bit, a_basis)
        measured = measure_qubit(qc, e_basis)   # Eve measures and disturbs the qubit
        eve_bits.append(measured)
    return eve_bits, eve_bases

def run_bb84(n_bits=100, with_eavesdropper=False, seed=42):
    alice_bits, alice_bases = alice_prepare(n_bits, seed=seed)

    if with_eavesdropper:
        # Eve intercepts between Alice and Bob
        intercepted_bits, intercepted_bases = simulate_eavesdropper(alice_bits, alice_bases)
        bob_bits, bob_bases = bob_measure(intercepted_bits, intercepted_bases, seed=seed + 1)
    else:
        bob_bits, bob_bases = bob_measure(alice_bits, alice_bases, seed=seed + 1)

    sifted_alice, sifted_bob = sift_key(alice_bits, bob_bits, alice_bases, bob_bases)
    error_rate, key_alice, key_bob = check_eavesdropping(sifted_alice, sifted_bob)

    return {
        'n_bits':        n_bits,
        'sifted_length': len(sifted_alice),
        'key_length':    len(key_alice),
        'error_rate':    round(error_rate, 3),
        'eavesdropped':  with_eavesdropper,
        'keys_match':    key_alice == key_bob,
    }

if __name__ == "__main__":
    print("BB84 without eavesdropper:")
    result = run_bb84(n_bits=100, with_eavesdropper=False)
    for k, v in result.items():
        print(f"  {k}: {v}")

    print("\nBB84 with eavesdropper (Eve gets caught):")
    result = run_bb84(n_bits=100, with_eavesdropper=True)
    for k, v in result.items():
        print(f"  {k}: {v}")
