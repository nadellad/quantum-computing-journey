from analyzer import (
    analyze_bb84_run,
    classical_search_cost,
    grover_search_cost,
    effective_security_bits,
    security_level,
)

def test_secure_exchange_verdict():
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=False, seed=42)
    assert report['key_exchange']['verdict'] == 'SECURE — key exchange successful'

def test_compromised_exchange_verdict():
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=True, seed=42)
    assert report['key_exchange']['verdict'] == 'ABORT — eavesdropper detected'

def test_eavesdrop_detected_flag():
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=True, seed=42)
    assert report['key_exchange']['eavesdrop_detected'] is True

def test_no_eavesdrop_detected_flag():
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=False, seed=42)
    assert report['key_exchange']['eavesdrop_detected'] is False

def test_report_has_key_exchange_fields():
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=False, seed=42)
    for field in ['n_bits_sent', 'sifted_key_length', 'final_key_length',
                  'error_rate', 'eavesdrop_detected', 'keys_match', 'verdict']:
        assert field in report['key_exchange']

def test_report_has_key_strength_fields():
    report = analyze_bb84_run(n_bits=200, with_eavesdropper=False, seed=42)
    for field in ['key_bits', 'post_quantum_bits', 'security_level',
                  'classical_cost', 'grover_cost', 'grover_speedup']:
        assert field in report['key_strength']

def test_grover_cost_is_sqrt_of_classical():
    for bits in [64, 128, 256]:
        assert abs(grover_search_cost(bits) - classical_search_cost(bits) ** 0.5) < 1

def test_classical_cost_doubles_per_bit():
    assert classical_search_cost(9) == 2 * classical_search_cost(8)

def test_grover_cost_less_than_classical():
    for bits in [64, 128, 256]:
        assert grover_search_cost(bits) < classical_search_cost(bits)

def test_effective_security_halved():
    assert effective_security_bits(256) == 128
    assert effective_security_bits(128) == 64
    assert effective_security_bits(64)  == 32

def test_security_levels():
    assert security_level(64)  == 'WEAK'        # 32 post-quantum bits
    assert security_level(128) == 'MODERATE'    # 64 post-quantum bits
    assert security_level(300) == 'STRONG'      # 150 post-quantum bits
    assert security_level(600) == 'VERY STRONG' # 300 post-quantum bits
