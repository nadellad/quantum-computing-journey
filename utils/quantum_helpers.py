from qiskit_aer import AerSimulator
import matplotlib.pyplot as plt

simulator = AerSimulator()

def run_circuit(qc, shots=1000):
    counts = simulator.run(qc, shots=shots).result().get_counts()
    return counts

def draw_circuit(qc, title='circuit'):
    fig = qc.draw('mpl')
    fig.suptitle(title)
    path = f"/tmp/{title.replace(' ', '_')}.png"
    fig.savefig(path)
    plt.close(fig)
    print(f"Circuit diagram saved to: {path}")

