# circuit_optimization.py
# Covers ways to make quantum circuits shorter and shallower before running them.
# On real hardware, every gate is a chance for noise to creep in — so fewer gates
# literally means better results. I was surprised that Qiskit can automatically
# detect and remove redundant gate pairs like HH or CXCX at the compiler level.
# Coming from classical computing I kept thinking of optimization as a "nice to have";
# here its basically mandatory if you want anything to work on real hardware.

from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import (
    Optimize1qGatesDecomposition,
    InverseCancellation,
)
from qiskit.circuit.library import HGate, XGate, CXGate
from qiskit_aer import AerSimulator
from utils.quantum_helpers import draw_circuit

def circuit_metrics(qc):
    return {
        'depth':      qc.depth(),
        'gate_count': qc.size(),
        'cx_count':   qc.count_ops().get('cx', 0),
    }

def print_metrics(label, qc):
    m = circuit_metrics(qc)
    print(f"  {label:30s} depth={m['depth']:3d}  gates={m['gate_count']:3d}  cx={m['cx_count']}")

# ── Optimization level comparison ─────────────────────────────────────────

# optimization levels 0-3: level 0 is basically no optimization (just maps gates),
# level 3 is the most agressive — it tries layout, routing, and gate synthesis all
# at once. I defaulted to level 3 for a while but learned that it can sometimes
# *increase* circuit depth due to layout choices. Level 1 or 2 is usually a safer
# starting point in my experience.
def transpile_levels(backend=None):
    """Compare transpilation at optimization levels 0-3"""
    if backend is None:
        backend = AerSimulator()

    qc = QuantumCircuit(3)
    qc.h(0); qc.cx(0, 1); qc.cx(1, 2)
    qc.h(0); qc.h(0)           # HH cancels
    qc.x(1); qc.x(1)           # XX cancels
    qc.cx(0, 1); qc.cx(0, 1)   # CXCX cancels
    qc.measure_all()
    draw_circuit(qc, title='before_optimization')

    results = {}
    for level in range(4):
        t = transpile(qc, backend=backend, optimization_level=level)
        results[level] = t
        print_metrics(f'level {level}', t)
    return results

# ── Manual pass manager ────────────────────────────────────────────────────

# the PassManager lets you pick exactly which optimizations to apply in which order.
# its more work than just setting optimization_level=3 but you get much more
# control — useful when you know something specific about your circuit structure
# that the generic optimizer doesnt know.
def inverse_cancellation():
    """Cancel adjacent inverse gate pairs: HH, XX"""
    qc = QuantumCircuit(2)
    qc.h(0); qc.h(0)       # should cancel
    qc.x(1); qc.x(1)       # should cancel
    qc.cx(0, 1)
    qc.measure_all()

    pm = PassManager([InverseCancellation([HGate(), XGate()])])
    optimized = pm.run(qc)
    draw_circuit(optimized, title='after_inverse_cancellation')
    return qc, optimized

def cx_cancellation():
    """Cancel adjacent CX pairs: CX CX = I"""
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1); qc.cx(0, 1)   # should cancel
    qc.measure_all()

    pm = PassManager([InverseCancellation([CXGate()])])
    optimized = pm.run(qc)
    draw_circuit(optimized, title='after_cx_cancellation')
    return qc, optimized

# merging single-qubit gates: three Rz rotations in a row are mathematically
# identical to one Rz with the angles summed. This one feels obvious in hindsight
# but I wasnt thinking about it that way when writing circuits — I'd just chain
# gates and let the optimizer clean up. Significant savings on deep circuits.
def optimize_1q_gates():
    """Merge consecutive single-qubit gates into one"""
    qc = QuantumCircuit(1)
    qc.rz(0.1, 0); qc.rz(0.2, 0); qc.rz(0.3, 0)  # 3 Rz -> 1 u1
    qc.measure_all()

    pm = PassManager([Optimize1qGatesDecomposition()])
    optimized = pm.run(qc)
    draw_circuit(optimized, title='after_1q_optimization')
    return qc, optimized

if __name__ == "__main__":
    sim = AerSimulator()

    print("Transpilation optimization levels:")
    transpile_levels(sim)

    print("\nInverse cancellation (HH, XX):")
    before, after = inverse_cancellation()
    print_metrics('before', before)
    print_metrics('after', after)

    print("\nCX cancellation (CX CX = I):")
    before, after = cx_cancellation()
    print_metrics('before', before)
    print_metrics('after', after)

    print("\nSingle-qubit gate merging (3x Rz -> 1x u1):")
    before, after = optimize_1q_gates()
    print_metrics('before', before)
    print_metrics('after', after)
