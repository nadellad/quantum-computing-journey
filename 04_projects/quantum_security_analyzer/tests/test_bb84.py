from bb84 import run_bb84, sift_key

def test_no_eavesdropper_keys_match():
    result = run_bb84(n_bits=100, with_eavesdropper=False, seed=42)
    assert result['keys_match'] is True

def test_no_eavesdropper_zero_errors():
    result = run_bb84(n_bits=100, with_eavesdropper=False, seed=42)
    assert result['error_rate'] == 0.0

def test_eavesdropper_introduces_errors():
    # use more bits so Eve disturbs enough of the sample to be detected reliably
    result = run_bb84(n_bits=500, with_eavesdropper=True, seed=42)
    assert result['error_rate'] > 0.0

def test_eavesdropper_keys_dont_match():
    result = run_bb84(n_bits=100, with_eavesdropper=True, seed=42)
    assert result['keys_match'] is False

def test_sifted_key_roughly_half():
    result = run_bb84(n_bits=200, with_eavesdropper=False, seed=42)
    assert 70 <= result['sifted_length'] <= 130

def test_key_shorter_than_sifted():
    result = run_bb84(n_bits=100, with_eavesdropper=False, seed=42)
    assert result['key_length'] < result['sifted_length']

def test_sift_key_same_basis_only():
    alice_bits  = [0, 1, 0, 1]
    bob_bits    = [0, 1, 0, 1]
    alice_bases = [0, 0, 1, 1]
    bob_bases   = [0, 0, 1, 1]
    sifted_a, sifted_b = sift_key(alice_bits, bob_bits, alice_bases, bob_bases)
    assert sifted_a == [0, 1, 0, 1]
    assert sifted_b == [0, 1, 0, 1]

def test_sift_key_no_match():
    sifted_a, sifted_b = sift_key([0, 1], [0, 1], [0, 0], [1, 1])
    assert sifted_a == []
    assert sifted_b == []
