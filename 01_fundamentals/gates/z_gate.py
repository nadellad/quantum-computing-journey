from qiskit import QuantumCircuit
from utils.quantum_helpers import run_circuit, draw_circuit

# Z Gate -- the phase flip gate
# This one took me a while to appreciate because its "invisible" in standard measurements.
# Z leaves |0> alone and flips the sign of |1> to -|1>. Since we measure in the Z basis,
# that sign change doesnt show up in the output counts at all.
# I kept thinking "whats the point then?" until I saw the H->Z->H trick below --
# thats when I realised phase is real and observable, just in a different basis.
# My understanding now: phase is like a hidden degree of freedom that you can
# manipulate and then "reveal" by rotating the measurment basis.

def apply_z_gate():
    # Z gate on |0> -> |0> (no effect on measurement)
    qc = QuantumCircuit(1)
    qc.z(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='apply_z_gate')

    return counts

def z_gate_on_one():
    # Z gate on |1> -> -|1> (phase flip, measurement still shows |1>)
    # the minus sign is a global phase here, which is physically meaningless on its own.
    # the interesting case is when |1> is part of a superposition -- then the relative
    # phase between the two terms actually matters and affects interference.
    qc = QuantumCircuit(1)
    qc.x(0)  # set to |1>
    qc.z(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='z_gate_on_one')

    return counts

def h_z_h():
    # H -> Z -> H: phase flip becomes bit flip, |0> -> |1>
    # this sequence is the "aha" moment for Z. H rotates into the X basis,
    # Z does its phase flip there (which now looks like a bit flip in that basis),
    # then H rotates back. the result: |0> comes out as |1>. deterministic!
    # so Z and X are related by a change of basis -- I wasnt expecting that at first.
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.z(0)
    qc.h(0)
    qc.measure_all()
    counts = run_circuit(qc)
    draw_circuit(qc, title='h_z_h')

    return counts

if __name__ == "__main__":
    print("Z gate on |0>:", apply_z_gate())
    print("Z gate on |1>:", z_gate_on_one())
    print("Z gate phase effect (H->Z->H):", h_z_h())
