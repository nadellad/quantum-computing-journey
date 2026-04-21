import numpy as np
from vqe import vqe_h2, vqe_ising_1d

def test_vqe_h2_energy():
    # H2 ground state energy should be close to exact value -1.857275
    np.random.seed(42)
    energy, _ = vqe_h2()
    assert abs(energy - (-1.857275)) < 0.01

def test_vqe_h2_params():
    # optimizer should return 4 parameters (2 layers * 2 qubits)
    np.random.seed(42)
    _, params = vqe_h2()
    assert len(params) == 4

def test_vqe_ising_energy():
    # Ising ground state energy should be below classical lower bound
    # for 3 qubits with J=1, h=0.5: classical ground state is -2 (all ZZ aligned)
    # quantum fluctuations push it lower
    np.random.seed(42)
    energy, _ = vqe_ising_1d(n_qubits=3)
    assert energy < -2.0

def test_vqe_ising_params():
    # optimizer should return 6 parameters (2 layers * 3 qubits)
    np.random.seed(42)
    _, params = vqe_ising_1d(n_qubits=3)
    assert len(params) == 6
