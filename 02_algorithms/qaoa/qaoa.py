# QAOA (Quantum Approximate Optimization Algorithm) — my notes
# QAOA is another hybrid algorithm, this time for combinatorial optimization problems.
# the classic example is MaxCut: partition graph nodes into two groups to maximize
# the number of edges that cross between the groups.
# the way it works: you alternate between a "cost" unitary (which encodes the problem)
# and a "mixer" unitary (which explores the solution space). the more layers p you use,
# the better the approximation — but also more circuit depth and more parameters to tune.
# what surprised me: with p=1 you already get a 0.693-approximation guarantee for MaxCut
# on any graph. thats a theoretical result and I find it pretty cool that a single-layer
# circuit can provably acheive that bound.
# I kept confusing gamma and beta — gamma controls the cost layer (problem), beta controls
# the mixer (exploration). easy to flip them when reading the literature because different
# papers use different conventions. its a bit annoying honestly.
# the negation in the expectation function (-sum(...)) is because scipy.minimize minimizes,
# but we want to maximize the cut. took me an embarassing amount of time to notice that.

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from scipy.optimize import minimize
import numpy as np
from utils.quantum_helpers import draw_circuit

sampler = StatevectorSampler()

def cost_layer(qc, gamma, edges):
    """Problem unitary: e^(-i*gamma*C) where C is the cost Hamiltonian"""
    # the CNOT-RZ-CNOT pattern implements e^(-i*gamma*Z_u Z_v) for each edge.
    # this clicked for me when I realized its just the ZZ interaction term exponentiated —
    # same pattern shows up in Ising model simulations too.
    for u, v in edges:
        qc.cx(u, v)
        qc.rz(2 * gamma, v)
        qc.cx(u, v)

def mixer_layer(qc, beta, n_qubits):
    """Mixer unitary: e^(-i*beta*B) where B = sum of X gates"""
    for i in range(n_qubits):
        qc.rx(2 * beta, i)

def qaoa_circuit(params, edges, n_qubits, p):
    """Build QAOA circuit with p layers"""
    gammas = params[:p]
    betas = params[p:]
    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))      # equal superposition
    for layer in range(p):
        cost_layer(qc, gammas[layer], edges)
        mixer_layer(qc, betas[layer], n_qubits)
    qc.measure_all()
    return qc

def compute_cost(bitstring, edges):
    """MaxCut cost: number of edges cut by the partition"""
    bits = [int(b) for b in reversed(bitstring)]
    return sum(1 for u, v in edges if bits[u] != bits[v])

def expectation(params, edges, n_qubits, p, shots=1024):
    """Average cost over measurement outcomes"""
    qc = qaoa_circuit(params, edges, n_qubits, p)
    pub = (qc,)
    result = sampler.run([pub], shots=shots).result()
    counts = result[0].data.meas.get_counts()
    total = sum(counts.values())
    return -sum(compute_cost(bs, edges) * cnt / total for bs, cnt in counts.items())

def qaoa_maxcut(edges, n_qubits, p=1):
    """Solve MaxCut using QAOA with p layers"""
    init_params = np.random.uniform(0, np.pi, 2 * p)

    result = minimize(
        expectation,
        init_params,
        args=(edges, n_qubits, p),
        method='COBYLA',
        options={'maxiter': 300}
    )

    # sample the optimized circuit to get the best partition
    # note: we sample again after optimization rather than using intermediate counts.
    # my understanding is that the optimization was using expectation values, not raw samples,
    # so we want a clean final sample from the converged parameters.
    qc = qaoa_circuit(result.x, edges, n_qubits, p)
    draw_circuit(qc, title=f'qaoa_maxcut_{n_qubits}q_p{p}')
    pub = (qc,)
    counts = sampler.run([pub], shots=1024).result()[0].data.meas.get_counts()
    best = max(counts, key=lambda bs: compute_cost(bs, edges))

    return best, compute_cost(best, edges), -result.fun

def qaoa_triangle():
    # MaxCut on a triangle: 3 nodes, max cut = 2
    edges = [(0, 1), (1, 2), (0, 2)]
    return qaoa_maxcut(edges, n_qubits=3, p=1)

def qaoa_square():
    # MaxCut on a square: 4 nodes, max cut = 4
    edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
    return qaoa_maxcut(edges, n_qubits=4, p=2)

if __name__ == "__main__":
    np.random.seed(42)

    bitstring, cut, avg = qaoa_triangle()
    print(f"Triangle MaxCut — best partition: {bitstring}, cut: {cut}, avg: {avg:.3f}")

    bitstring, cut, avg = qaoa_square()
    print(f"Square MaxCut   — best partition: {bitstring}, cut: {cut}, avg: {avg:.3f}")
