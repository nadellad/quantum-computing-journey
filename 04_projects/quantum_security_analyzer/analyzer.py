import math
from bb84 import run_bb84

# Quantum Security Analyzer
#
# Analyzes two things:
#   1. BB84 key quality  — was the key exchange secure? any eavesdropping?
#   2. Key strength      — how does Grover's algorithm affect brute-force search?
#
# Classical brute-force: O(2^n) for an n-bit key
# Grover's speedup:      O(2^(n/2)) — effectively halves the key length in security terms
# Rule of thumb:         a 256-bit key has 128-bit post-quantum security
#
# My personal notes on this file:
# I built this to tie together two things that seemed totally separate at first —
# quantum key distribution (BB84) and Grover's algorithm. The connection that
# surprised me: BB84 generates keys, and Grover tells you how quantum-resistant
# those keys actually are once they exist. You can have a perfect key exchange
# and still have a weak key if it isnt long enough. Thats the part I wasnt
# expecting when I started this project.
#
# The 5% error rate threshold for eavesdropping detection was a bit arbitrary to me
# at first — I kept asking "why 5% and not 3%?" Turns out its a tradeoff between
# sensitivity and false positives from legitimate channel noise. Real QKD systems
# use more sophisticated statistical tests but this captures the core idea.

# classical search is O(2^n) — you try half the key space on average.
# for a 256-bit key thats more operations than atoms in the observable universe,
# which is why we felt safe with 256-bit keys... until Grover came along.
def classical_search_cost(key_length):
    """Number of operations to brute-force an n-bit key classically"""
    return 2 ** key_length

# Grover's gives a quadratic speedup — O(sqrt(2^n)) = O(2^(n/2)).
# this clicked for me when I mapped it to the security_bits function below:
# a 256-bit key only gives you 128 bits of security against a quantum attacker.
# the recieve-no-benefit intuition I had before was totally wrong.
def grover_search_cost(key_length):
    """Number of quantum operations to brute-force an n-bit key with Grover's"""
    return 2 ** (key_length / 2)

def effective_security_bits(key_length):
    """Post-quantum security level in bits (Grover halves the exponent)"""
    return key_length // 2

def security_level(key_length):
    """Classify key strength under quantum attack"""
    bits = effective_security_bits(key_length)
    if bits < 64:
        return 'WEAK'
    elif bits < 128:
        return 'MODERATE'
    elif bits < 256:
        return 'STRONG'
    return 'VERY STRONG'

# this function is the main integration point — it runs BB84 then feeds the
# resulting key length into the Grover analysis. I like that it puts both
# halves of the story in one place. The seed parameter is there so my results
# are reproducible, which matters a lot when youre trying to debug BB84 output.
def analyze_bb84_run(n_bits=200, with_eavesdropper=False, seed=42):
    """
    Run BB84 and produce a full security report.
    Covers:
      - Key exchange health (error rate, eavesdropping detection)
      - Key length and post-quantum security level
      - Classical vs Grover brute-force cost comparison
    """
    result = run_bb84(n_bits=n_bits, with_eavesdropper=with_eavesdropper, seed=seed)
    key_len = result['key_length']

    classical_cost = classical_search_cost(key_len)
    quantum_cost   = grover_search_cost(key_len)
    pq_bits        = effective_security_bits(key_len)
    level          = security_level(key_len)

    eavesdrop_detected = result['error_rate'] > 0.05

    report = {
        'key_exchange': {
            'n_bits_sent':       result['n_bits'],
            'sifted_key_length': result['sifted_length'],
            'final_key_length':  key_len,
            'error_rate':        result['error_rate'],
            'eavesdrop_detected': eavesdrop_detected,
            'keys_match':        result['keys_match'],
            'verdict':           'ABORT — eavesdropper detected' if eavesdrop_detected
                                 else 'SECURE — key exchange successful',
        },
        'key_strength': {
            'key_bits':               key_len,
            'post_quantum_bits':      pq_bits,
            'security_level':         level,
            'classical_cost':         f'2^{key_len} = {classical_cost:.2e}',
            'grover_cost':            f'2^{key_len//2} = {quantum_cost:.2e}',
            'grover_speedup':         f'{classical_cost / quantum_cost:.2e}x faster',
        }
    }
    return report

def print_report(report):
    print("=" * 50)
    print("KEY EXCHANGE")
    print("=" * 50)
    for k, v in report['key_exchange'].items():
        print(f"  {k:25s}: {v}")

    print()
    print("=" * 50)
    print("KEY STRENGTH (post-quantum)")
    print("=" * 50)
    for k, v in report['key_strength'].items():
        print(f"  {k:25s}: {v}")

if __name__ == "__main__":
    print("\n--- Secure exchange (no eavesdropper) ---")
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=False)
    print_report(report)

    print("\n--- Compromised exchange (with eavesdropper) ---")
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=True)
    print_report(report)
