from circuit_optimization import (
    transpile_levels,
    inverse_cancellation,
    cx_cancellation,
    optimize_1q_gates,
    circuit_metrics,
)
from qiskit_aer import AerSimulator

def test_transpile_level0_vs_level1():
    # level 1 should reduce depth and gate count vs level 0
    results = transpile_levels(AerSimulator())
    assert results[1].depth() < results[0].depth()
    assert results[1].size() < results[0].size()

def test_transpile_levels_monotonic():
    # level 1+ should never be worse than level 0
    results = transpile_levels(AerSimulator())
    for level in [1, 2, 3]:
        assert results[level].size() <= results[0].size()

def test_inverse_cancellation_depth():
    before, after = inverse_cancellation()
    assert after.depth() < before.depth()

def test_inverse_cancellation_gates():
    before, after = inverse_cancellation()
    assert after.size() < before.size()

def test_cx_cancellation_removes_cx():
    before, after = cx_cancellation()
    assert after.count_ops().get('cx', 0) < before.count_ops().get('cx', 0)

def test_cx_cancellation_depth():
    before, after = cx_cancellation()
    assert after.depth() < before.depth()

def test_1q_gate_merging_reduces_gates():
    before, after = optimize_1q_gates()
    assert after.size() < before.size()

def test_1q_gate_merging_depth():
    before, after = optimize_1q_gates()
    assert after.depth() < before.depth()
