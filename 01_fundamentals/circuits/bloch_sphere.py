# Bloch sphere visualizations -- mapping single-qubit states to points on a sphere.
# In plain English: every single-qubit quantum state corresponds to exactly one point
# on the surface of a unit sphere. |0> sits at the top (north pole), |1> at the bottom,
# and superpositions live on the equator or somewhere in between.
# What surprised me: I assumed "superposition" just meant "between 0 and 1" but the
# Bloch sphere shows theres a whole extra dimension -- the phase -- that determines
# where on the equator you land. The Y axis states genuinely confused me at first
# because I wasnt thinking about complex amplitudes, only real ones.
# this visualization was the single best thing I did to stop thinking of qubits as
# "just probabilistic bits". they really are something different.

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit.visualization import plot_bloch_multivector
import matplotlib.pyplot as plt

def save_bloch(state, title):
    fig = plot_bloch_multivector(state)
    fig.suptitle(title)
    path = f"/tmp/{title}.png"
    fig.savefig(path)
    plt.close(fig)
    print(f"Bloch sphere saved to: {path}")

def bloch_zero():
    # |0>: north pole of Bloch sphere
    # no gates needed -- a fresh qubit starts at |0> by convention.
    # my understanding: the north pole is the "resting state", the default.
    qc = QuantumCircuit(1)
    state = Statevector(qc)
    save_bloch(state, 'bloch_zero')
    return state

def bloch_one():
    # |1>: south pole of Bloch sphere
    # X gate flips the qubit from north to south pole -- a full 180 degree rotation around X.
    # I kept confusing X with Z early on; X is the quantum NOT gate, Z just flips the phase.
    qc = QuantumCircuit(1)
    qc.x(0)
    state = Statevector(qc)
    save_bloch(state, 'bloch_one')
    return state

def bloch_plus():
    # |+> = H|0>: positive X axis
    # H rotates the north pole 90 degrees around the Y axis, landing on the positive X axis.
    # this is the equal superposition state -- 50/50 chance of measuring 0 or 1.
    # seeing it on the Bloch sphere really helped me understand what H actually does geometrically.
    qc = QuantumCircuit(1)
    qc.h(0)
    state = Statevector(qc)
    save_bloch(state, 'bloch_plus')
    return state

def bloch_minus():
    # |-> = HX|0>: negative X axis
    # X flips to south pole first, then H rotates to the negative X side.
    # took me a while to get that |+> and |-> look identical in mesurement histograms
    # (both give 50/50) but theyre completely different states on the Bloch sphere.
    qc = QuantumCircuit(1)
    qc.x(0)
    qc.h(0)
    state = Statevector(qc)
    save_bloch(state, 'bloch_minus')
    return state

def bloch_y_plus():
    # |i> = S|+>: positive Y axis
    # S gate adds a 90 degree phase shift (multiplies |1> amplitude by i).
    # starting from |+> on the X axis, S rotates us around Z to land on positive Y.
    # the Y axis states are the ones that really drove home that phase is a real thing,
    # not just a mathematical conveinence.
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.s(0)
    state = Statevector(qc)
    save_bloch(state, 'bloch_y_plus')
    return state

def bloch_y_minus():
    # |-i> = S†|+>: negative Y axis
    # S† (S-dagger) is the conjugate transpose of S -- it rotates the other way around Z.
    # so instead of landing at +Y we land at -Y. my understanding is S† undoes what S does,
    # same way X† = X (X is its own inverse) but S† != S.
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.sdg(0)
    state = Statevector(qc)
    save_bloch(state, 'bloch_y_minus')
    return state

if __name__ == "__main__":
    bloch_zero()
    bloch_one()
    bloch_plus()
    bloch_minus()
    bloch_y_plus()
    bloch_y_minus()
