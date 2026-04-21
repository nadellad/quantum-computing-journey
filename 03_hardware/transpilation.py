# transpilation.py
# Transpilation is the step that converts your abstract circuit into something
# a specific piece of hardware can actually run. I thought it was just a fancy
# word for compilation but its much more involved — the chip has a fixed set of
# native gates AND a fixed qubit connectivity graph, so the transpiler has to
# remap your logical qubits onto physical ones and insert SWAP gates wherever
# your circuit needs connections the hardware doesnt have. Finding this out
# explained why my circuits kept coming out way deeper than I wrote them.

from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap
from qiskit_aer import AerSimulator
from utils.quantum_helpers import draw_circuit

def circuit_metrics(qc):
    ops = qc.count_ops()
    return {
        'depth':      qc.depth(),
        'gate_count': qc.size(),
        'cx_count':   ops.get('cx', 0) + ops.get('ecr', 0) + ops.get('cz', 0),
    }

def print_metrics(label, qc):
    m = circuit_metrics(qc)
    print(f"  {label:35s} depth={m['depth']:3d}  gates={m['gate_count']:3d}  cx={m['cx_count']}")

def sample_circuit():
    qc = QuantumCircuit(4)
    qc.h(0)
    qc.cx(0, 1); qc.cx(1, 2); qc.cx(2, 3)
    qc.rz(0.5, 0); qc.rx(0.3, 1)
    qc.cx(0, 3); qc.cx(1, 3)
    qc.measure_all()
    return qc

# basis gates: different hardware families use different native gates.
# IBM uses cx+u (or ecr on newer chips), Rigetti uses cz-based sets.
# I kept confusing basis gates with the gates I write in my circuit —
# basis gates are what the physical hardware can execute, not what I specify.
# The transpiler decomposes my abstract gates into whatever the target chip understands.
def transpile_to_basis_gates():
    """Transpile to different native gate sets"""
    qc = sample_circuit()
    draw_circuit(qc, title='transpile_original')

    basis_cx   = transpile(qc, basis_gates=['cx', 'u'],    optimization_level=1)
    basis_ecr  = transpile(qc, basis_gates=['ecr', 'rz', 'x', 'sx'], optimization_level=1)
    basis_cz   = transpile(qc, basis_gates=['cz', 'rz', 'h'],        optimization_level=1)

    print_metrics('original',   qc)
    print_metrics('basis: cx+u',      basis_cx)
    print_metrics('basis: ecr+rz+sx', basis_ecr)
    print_metrics('basis: cz+rz+h',   basis_cz)
    return qc, basis_cx, basis_ecr, basis_cz

# coupling map routing: this is where things get expensive. If qubit 0 needs
# to interact with qubit 3 but they arent physically adjacent, you have to
# SWAP them closer first — and each SWAP is 3 CX gates. On a linear chain
# this adds up fast. This example really illustrated why qubit layout matters
# so much and why people spend time on qubit mapping heuristics.
def transpile_with_coupling_map():
    """Transpile with a constrained coupling map — adds SWAP gates for routing"""
    qc = sample_circuit()

    # linear chain: 0-1-2-3, no direct 0-3 or 1-3 connections
    linear = CouplingMap([[0,1],[1,0],[1,2],[2,1],[2,3],[3,2]])

    # fully connected: all pairs allowed
    full = CouplingMap.from_full(4)

    t_linear = transpile(qc, coupling_map=linear, optimization_level=1)
    t_full   = transpile(qc, coupling_map=full,   optimization_level=1)

    print_metrics('linear coupling map', t_linear)
    print_metrics('full coupling map',   t_full)
    draw_circuit(t_linear, title='transpile_linear_coupling')
    return t_linear, t_full

def transpile_to_hardware():
    """Transpile to local AerSimulator (mimics real backend gate set)"""
    qc = sample_circuit()
    backend = AerSimulator()
    t = transpile(qc, backend=backend, optimization_level=2)
    draw_circuit(t, title='transpile_to_aer')
    print_metrics('aer backend', t)
    return t

if __name__ == "__main__":
    print("Basis gate sets:")
    transpile_to_basis_gates()

    print("\nCoupling map routing:")
    transpile_with_coupling_map()

    print("\nHardware backend:")
    transpile_to_hardware()
