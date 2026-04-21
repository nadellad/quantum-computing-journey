from z_gate import apply_z_gate, z_gate_on_one, h_z_h

def test_apply_z_gate():
    # Z on |0> -> |0>, phase flip has no measurable effect
    counts = apply_z_gate()
    assert '0' in counts
    assert counts.get('1', 0) == 0

def test_z_gate_on_one():
    # Z on |1> -> -|1>, still measures as |1>
    counts = z_gate_on_one()
    assert '1' in counts
    assert counts.get('0', 0) == 0

def test_h_z_h():
    # H -> Z -> H flips |0> to |1>, phase becomes bit flip
    counts = h_z_h()
    assert '1' in counts
    assert counts.get('0', 0) == 0
