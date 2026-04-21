# Variational Quantum Eigensolver (VQE) — my notes
# VQE is a hybrid quantum-classical algorithm. the quantum computer evaluates the
# energy <psi|H|psi> for a given set of parameters, and then a classical optimizer
# updates those parameters to minimze the energy. repeat until converged.
# what surprised me: its not that different from training a neural network — you have
# a parametrized model, a loss function, and gradient-free optimization (COBYLA here).
# the "quantum" part is that the model state lives in an exponentially large Hilbert space
# that you couldn't simulate efficiently classically for large systems.
# I kept confusing the ansatz with the Hamiltonian at first. the ansatz is the circuit
# (the model), the Hamiltonian is what you're measuring (the loss). took me a few reads to
# separate those two things clearly in my head.
# also the Pauli string notation (like 'ZI', 'XX') wasnt obvious to me initially —
# each letter refers to a qubit, rightmost is qubit 0. the ordering is easy to get backwards.

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp
from scipy.optimize import minimize
import numpy as np
from utils.quantum_helpers import draw_circuit

estimator = StatevectorEstimator()

def ansatz(n_qubits, params):
    """Hardware-efficient ansatz: Ry rotations + CNOT entanglement"""
    # two layers of Ry rotations with CNOT entanglement in between.
    # "hardware efficient" means its designed to run with minimal overhead on real devices.
    # the expressibility here is limited — for harder problems you'd need more layers or
    # a different ansatz architecture entirely. this is one of the known limitations of VQE.
    qc = QuantumCircuit(n_qubits)
    for i in range(n_qubits):
        qc.ry(params[i], i)
    for i in range(n_qubits - 1):
        qc.cx(i, i + 1)
    for i in range(n_qubits):
        qc.ry(params[n_qubits + i], i)
    return qc

def expectation(params, hamiltonian, n_qubits):
    """Compute <ψ(params)|H|ψ(params)>"""
    qc = ansatz(n_qubits, params)
    qc_param = qc.copy()
    pub = (qc_param, hamiltonian)
    result = estimator.run([pub]).result()
    return result[0].data.evs.item()

def vqe_h2():
    """Ground state energy of H2 molecule (simplified Hamiltonian)"""
    # H2 Hamiltonian near equilibrium bond length (simplified)
    # these coefficients come from second quantization + Jordan-Wigner transform of the
    # molecular Hamiltonian. I dont fully understand the derivation yet but the numbers
    # are standard for H2 at ~0.735 angstrom bond length.
    hamiltonian = SparsePauliOp.from_list([
        ('II', -1.0523732),
        ('IZ',  0.3979374),
        ('ZI', -0.3979374),
        ('ZZ', -0.0112801),
        ('XX',  0.1809270),
    ])
    n_qubits = 2
    n_params = 2 * n_qubits
    init_params = np.random.uniform(0, np.pi, n_params)

    result = minimize(
        expectation,
        init_params,
        args=(hamiltonian, n_qubits),
        method='COBYLA',
        options={'maxiter': 500}
    )

    qc = ansatz(n_qubits, result.x)
    draw_circuit(qc, title='vqe_h2_ansatz')

    return result.fun, result.x

def vqe_ising_1d(n_qubits=3, j=1.0, h=0.5):
    """Ground state of 1D transverse-field Ising model: -J*sum(ZZ) - h*sum(X)"""
    terms = []
    for i in range(n_qubits - 1):
        zz = 'I' * (n_qubits - i - 2) + 'ZZ' + 'I' * i
        terms.append((zz, -j))
    for i in range(n_qubits):
        x = 'I' * (n_qubits - i - 1) + 'X' + 'I' * i
        terms.append((x, -h))

    hamiltonian = SparsePauliOp.from_list(terms)
    n_params = 2 * n_qubits
    init_params = np.random.uniform(0, np.pi, n_params)

    result = minimize(
        expectation,
        init_params,
        args=(hamiltonian, n_qubits),
        method='COBYLA',
        options={'maxiter': 500}
    )

    qc = ansatz(n_qubits, result.x)
    draw_circuit(qc, title=f'vqe_ising_{n_qubits}q_ansatz')

    return result.fun, result.x

if __name__ == "__main__":
    np.random.seed(42)

    energy, params = vqe_h2()
    print(f"H2 ground state energy: {energy:.6f} (exact: -1.857275)")

    energy, params = vqe_ising_1d(n_qubits=3)
    print(f"Ising 1D ground state energy: {energy:.6f}")
