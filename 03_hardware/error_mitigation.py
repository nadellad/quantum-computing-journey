# error_mitigation.py
# This file covers techniques for wringing better results out of noisy hardware
# without needing perfect qubits. My understanding going in was that you either
# have a good quantum computer or you dont — I didnt realize you could do math
# *around* the noise after the fact. Two approaches here: calibration matrix
# correction for readout errors, and zero noise extrapolation (ZNE) for gate errors.
# ZNE in particular felt almost like cheating when I first saw it.

from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error, ReadoutError
import numpy as np

def noisy_sim(noise_model):
    return AerSimulator(noise_model=noise_model)

def readout_noise_model(p_err=0.08):
    noise = NoiseModel()
    noise.add_all_qubit_readout_error(
        ReadoutError([[1 - p_err, p_err], [p_err, 1 - p_err]])
    )
    return noise

def depolarizing_noise_model(p=0.05):
    noise = NoiseModel()
    noise.add_all_qubit_quantum_error(depolarizing_error(p, 1), ['h', 'x'])
    noise.add_all_qubit_quantum_error(depolarizing_error(p * 3, 2), ['cx'])
    return noise

# measurement error mitigation: you run calibration circuits first (just measuring
# |0> and |1> directly) to figure out how badly your detector is lying to you.
# Then you use that calibration matrix to "un-lie" your real results. Took me
# a couple reads to understand why you need np.linalg.solve here and not just
# divide — the matrix accounts for crosstalk between bit positions.
def measurement_error_mitigation(shots=4096):
    """Correct readout errors using a calibration matrix"""
    sim = noisy_sim(readout_noise_model(p_err=0.08))

    # calibrate: measure |0> and |1> to build correction matrix
    qc0 = QuantumCircuit(1); qc0.measure_all()
    qc1 = QuantumCircuit(1); qc1.x(0); qc1.measure_all()
    c0 = sim.run(qc0, shots=shots).result().get_counts()
    c1 = sim.run(qc1, shots=shots).result().get_counts()

    cal = np.array([
        [c0.get('0', 0) / shots, c1.get('0', 0) / shots],
        [c0.get('1', 0) / shots, c1.get('1', 0) / shots]
    ])

    # noisy measurement of X gate (should give |1>)
    qc = QuantumCircuit(1); qc.x(0); qc.measure_all()
    counts = sim.run(qc, shots=shots).result().get_counts()
    noisy = np.array([counts.get('0', 0), counts.get('1', 0)]) / shots

    corrected = np.linalg.solve(cal, noisy)
    return noisy.tolist(), corrected.tolist()

# ZNE (zero noise extrapolation): this clicked when I thought of it like a physics
# experiment — you deliberately make things *worse* in a controlled way (2x noise,
# 3x noise) so you can fit a line and extrapolate back to 0 noise. Its kind of
# beautiful that you can extract signal by intentionally degrading it. The linear
# fit here is the simplest version; higher-order fits give better results but need
# more circuit executions, which gets expensive on real hardware.
def zne(shots=4096):
    """Zero Noise Extrapolation: run at noise scales 1x, 2x, 3x and extrapolate to 0"""
    def zz_expectation(noise_scale):
        noise = depolarizing_noise_model(p=0.05 * noise_scale)
        sim = noisy_sim(noise)
        qc = QuantumCircuit(2); qc.h(0); qc.cx(0, 1); qc.measure_all()
        counts = sim.run(qc, shots=shots).result().get_counts()
        total = sum(counts.values())
        return (counts.get('00', 0) + counts.get('11', 0) -
                counts.get('01', 0) - counts.get('10', 0)) / total

    scales = [1, 2, 3]
    values = [zz_expectation(s) for s in scales]
    extrapolated = float(np.polyval(np.polyfit(scales, values, deg=1), 0))
    return scales, values, extrapolated

if __name__ == "__main__":
    noisy, corrected = measurement_error_mitigation()
    print("Measurement error mitigation (X gate, ideal: [0, 1]):")
    print(f"  Noisy:     {[round(x, 3) for x in noisy]}")
    print(f"  Corrected: {[round(x, 3) for x in corrected]}")

    scales, values, extrapolated = zne()
    print("\nZero Noise Extrapolation (Bell <ZZ>, ideal: 1.0):")
    for s, v in zip(scales, values):
        print(f"  scale={s}x: {v:.4f}")
    print(f"  Extrapolated: {extrapolated:.4f}")
