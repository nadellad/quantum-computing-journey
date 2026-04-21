from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime import SamplerV2 as Sampler
from connect_ibm import get_service, get_least_busy
from utils.quantum_helpers import draw_circuit

def run_bell_state(backend=None, shots=1024):
    """Run a Bell state circuit on IBM hardware"""
    if backend is None:
        backend = get_least_busy(min_qubits=2)

    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()

    qc_t = transpile(qc, backend=backend)
    draw_circuit(qc_t, title='hardware_bell_transpiled')

    sampler = Sampler(backend)
    job = sampler.run([qc_t], shots=shots)
    print(f"Job ID: {job.job_id()}")
    result = job.result()

    counts = result[0].data.meas.get_counts()
    return counts, job.job_id()

def run_ghz_state(n_qubits=3, backend=None, shots=1024):
    """Run a GHZ state circuit on IBM hardware"""
    if backend is None:
        backend = get_least_busy(min_qubits=n_qubits)

    qc = QuantumCircuit(n_qubits)
    qc.h(0)
    for i in range(n_qubits - 1):
        qc.cx(0, i + 1)
    qc.measure_all()

    qc_t = transpile(qc, backend=backend)
    draw_circuit(qc_t, title=f'hardware_ghz_{n_qubits}q_transpiled')

    sampler = Sampler(backend)
    job = sampler.run([qc_t], shots=shots)
    print(f"Job ID: {job.job_id()}")
    result = job.result()

    counts = result[0].data.meas.get_counts()
    return counts, job.job_id()

def fetch_job(job_id):
    """Retrieve results from a previously submitted job by ID"""
    service = get_service()
    job = service.job(job_id)
    status = job.status()
    print(f"Job {job_id}: {status}")

    if status.name == 'DONE':
        result = job.result()
        counts = result[0].data.meas.get_counts()
        return counts

    return None

if __name__ == "__main__":
    print("Running Bell state on hardware...")
    counts, job_id = run_bell_state(shots=1024)
    print(f"Bell state counts: {counts}")
    print(f"Job ID: {job_id}")
