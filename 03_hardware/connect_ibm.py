import os
from qiskit_ibm_runtime import QiskitRuntimeService

def save_account(token, overwrite=False):
    """Save IBM Quantum credentials locally (only needed once)"""
    QiskitRuntimeService.save_account(
        channel='ibm_quantum_platform',
        token=token,
        overwrite=overwrite
    )
    print("Account saved.")

def get_service():
    """Load IBM Quantum service from saved account or IBM_TOKEN env var"""
    token = os.environ.get('IBM_TOKEN')
    if token:
        return QiskitRuntimeService(channel='ibm_quantum_platform', token=token)
    return QiskitRuntimeService(channel='ibm_quantum_platform')

def list_backends(min_qubits=1, operational_only=True):
    """List available IBM backends filtered by qubit count"""
    service = get_service()
    backends = service.backends(
        min_num_qubits=min_qubits,
        operational=operational_only
    )
    for b in backends:
        print(f"  {b.name:40s} qubits={b.num_qubits}")
    return backends

def get_least_busy(min_qubits=5):
    """Return the least busy backend with at least min_qubits"""
    service = get_service()
    backend = service.least_busy(min_num_qubits=min_qubits, operational=True)
    print(f"Least busy: {backend.name} ({backend.num_qubits} qubits)")
    return backend

def get_backend(name):
    """Get a specific backend by name"""
    service = get_service()
    backend = service.backend(name)
    print(f"Backend: {backend.name} — {backend.num_qubits} qubits")
    return backend

if __name__ == "__main__":
    # set IBM_TOKEN env var or call save_account() once before running
    try:
        print("Available backends:")
        list_backends(min_qubits=1)
        print()
        get_least_busy(min_qubits=5)
    except Exception as e:
        print(f"Could not connect to IBM Quantum: {e}")
        print("Set IBM_TOKEN env var or call save_account(token) first.")
