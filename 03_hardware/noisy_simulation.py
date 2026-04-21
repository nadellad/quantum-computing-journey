# noisy_simulation.py
# This file is about simulating real quantum hardware noise in software.
# I was honestly surprised by how many *different kinds* of noise there are —
# I kept thinking noise was just one thing, like static on a radio. Turns out
# depolarizing, thermal relaxation, and readout errors are all distinct mechanisms
# and you have to model them separately. The gap between ideal simulation and
# what you actually get on IBM hardware was way bigger than I expected.

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, thermal_relaxation_error, ReadoutError
from utils.quantum_helpers import draw_circuit

# depolarizing error: each gate has some probability of randomly flipping
# or rotating the qubit state. its a fairly simple model but still useful
# for getting a feel for gate fidelity before touching real hardware.
def build_depolarizing_noise(p1=0.01, p2=0.05):
    """Single-qubit depolarizing error p1, two-qubit p2"""
    noise_model = NoiseModel()
    noise_model.add_all_qubit_quantum_error(depolarizing_error(p1, 1), ['h', 'x', 'rz'])
    noise_model.add_all_qubit_quantum_error(depolarizing_error(p2, 2), ['cx'])
    return noise_model

# thermal relaxation: this one took me a while to get. T1 is energy relaxation
# (qubit decays from |1> to |0>) and T2 is dephasing (qubit loses phase coherence).
# I kept confusing T1 with T2 until I thought of T1 as "how long til it falls asleep"
# and T2 as "how long til it forgets which direction it was pointing". Gate times are
# in nanoseconds — real IBM hardware is roughly in this ballpark.
def build_thermal_noise(t1=50e3, t2=70e3, gate_time_1q=50, gate_time_2q=300):
    """Thermal relaxation noise using T1/T2 times (in nanoseconds)"""
    noise_model = NoiseModel()
    error_1q = thermal_relaxation_error(t1, t2, gate_time_1q)
    error_2q = thermal_relaxation_error(t1, t2, gate_time_2q).expand(
                thermal_relaxation_error(t1, t2, gate_time_2q))
    noise_model.add_all_qubit_quantum_error(error_1q, ['h', 'x', 'rz'])
    noise_model.add_all_qubit_quantum_error(error_2q, ['cx'])
    return noise_model

# readout error: this clicked when I realized the mesurement itself is a physical
# operation that can go wrong — youre not just passively observing, youre poking
# the qubit with a microwave pulse and the detector isnt perfect. Even if your
# gates are flawless, a 5% readout error rate will completely muddy your results.
def build_readout_noise(p_meas=0.05):
    """Readout (measurement) error: p_meas chance of flipping 0<->1"""
    noise_model = NoiseModel()
    readout_error = ReadoutError([[1 - p_meas, p_meas], [p_meas, 1 - p_meas]])
    noise_model.add_all_qubit_readout_error(readout_error)
    return noise_model

def run_noisy(qc, noise_model, shots=1000):
    simulator = AerSimulator(noise_model=noise_model)
    return simulator.run(qc, shots=shots).result().get_counts()

# comparing ideal vs noisy runs side by side was a real eye-opener.
# on real IBM hardware I've seen Bell states with ~5-8% error just from gate noise,
# thats enough to seriously mess up any algorithm that relies on clean entanglement.
def ideal_vs_depolarizing():
    """Compare ideal Bell state to depolarizing noise"""
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    draw_circuit(qc, title='noisy_bell_circuit')

    ideal = AerSimulator().run(qc, shots=1000).result().get_counts()
    noisy = run_noisy(qc, build_depolarizing_noise(p1=0.05, p2=0.15))
    return ideal, noisy

def ideal_vs_thermal():
    """Compare ideal GHZ state to thermal relaxation noise"""
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(0, 2)
    qc.measure_all()

    ideal = AerSimulator().run(qc, shots=1000).result().get_counts()
    noisy = run_noisy(qc, build_thermal_noise())
    return ideal, noisy

def ideal_vs_readout():
    """Compare ideal X gate to readout error"""
    qc = QuantumCircuit(1)
    qc.x(0)
    qc.measure_all()

    ideal = AerSimulator().run(qc, shots=1000).result().get_counts()
    noisy = run_noisy(qc, build_readout_noise(p_meas=0.1))
    return ideal, noisy

if __name__ == "__main__":
    ideal, noisy = ideal_vs_depolarizing()
    print("Depolarizing noise (Bell state):")
    print(f"  Ideal: {ideal}")
    print(f"  Noisy: {noisy}")

    ideal, noisy = ideal_vs_thermal()
    print("Thermal relaxation noise (GHZ state):")
    print(f"  Ideal: {ideal}")
    print(f"  Noisy: {noisy}")

    ideal, noisy = ideal_vs_readout()
    print("Readout noise (X gate):")
    print(f"  Ideal: {ideal}")
    print(f"  Noisy: {noisy}")
