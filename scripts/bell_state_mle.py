"""Physical maximum-likelihood reconstruction for two-qubit Pauli tomography."""
import math

import numpy as np
from scipy.optimize import minimize

PAULI = {
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}
I2 = np.eye(2, dtype=complex)
PHI = np.array([1, 0, 0, 1], dtype=complex) / math.sqrt(2)


def _lower_triangular(parameters):
    """Map 16 real parameters to a complex lower-triangular 4x4 factor."""
    t = np.zeros((4, 4), dtype=complex)
    k = 0
    for i in range(4):
        t[i, i] = np.exp(np.clip(parameters[k], -12.0, 4.0))
        k += 1
        for j in range(i):
            t[i, j] = parameters[k] + 1j * parameters[k + 1]
            k += 2
    return t


def density_from_parameters(parameters):
    t = _lower_triangular(np.asarray(parameters, dtype=float))
    product = t @ t.conj().T
    return product / np.trace(product).real


def _measurement_model(basis_pair, calibrations):
    b0, b1 = basis_pair
    projectors = []
    for bit1 in (0, 1):
        p1 = (I2 + (1 if bit1 == 0 else -1) * PAULI[b1]) / 2
        for bit0 in (0, 1):
            p0 = (I2 + (1 if bit0 == 0 else -1) * PAULI[b0]) / 2
            projectors.append(np.kron(p1, p0))
    ideal = np.asarray(projectors)
    response = np.kron(calibrations[(1, b1)], calibrations[(0, b0)])
    return response @ ideal.reshape(4, 16).T


def reconstruct_mle(distributions, calibrations, max_iterations=2500):
    """Fit a physical rho to all nine observed distributions.

    Calibration matrices are treated as fixed empirical estimates. The
    multinomial likelihood includes the measured readout response matrices.
    """
    models = {
        key: _measurement_model(key, calibrations)
        for key in distributions
    }
    observations = {
        key: np.asarray(value, dtype=float)
        for key, value in distributions.items()
    }
    for key, observed in observations.items():
        if observed.shape != (4,) or np.any(observed < 0):
            raise ValueError(f"Invalid observed distribution for {key}.")
        if not np.isclose(observed.sum(), 1.0, atol=1e-6):
            raise ValueError(f"Distribution {key} is not normalized.")

    def objective(parameters):
        rho = density_from_parameters(parameters)
        total = 0.0
        for key, model in models.items():
            probabilities = np.real(np.einsum("i,ijk->k", np.ones(4), np.zeros((4,4,16)))) if False else None
            # Each row of model is an observed outcome projector, flattened.
            predicted = np.real(model @ rho.reshape(16))
            predicted = np.clip(predicted, 1e-12, 1.0)
            total -= float(np.dot(observations[key], np.log(predicted)))
        return total

    initial = np.zeros(16, dtype=float)
    result = minimize(
        objective, initial, method="L-BFGS-B",
        bounds=[(-8.0, 2.0)] * 4 + [(-3.0, 3.0)] * 12,
        options={"maxiter": max_iterations, "ftol": 1e-12, "maxls": 40},
    )
    rho = density_from_parameters(result.x)
    eigenvalues = np.linalg.eigvalsh(rho)
    fidelity = float(np.real(np.vdot(PHI, rho @ PHI)))
    purity = float(np.real(np.trace(rho @ rho)))
    return {
        "rho_real": rho.real.tolist(),
        "rho_imag": rho.imag.tolist(),
        "bell_phi_plus_fidelity": fidelity,
        "purity": purity,
        "minimum_density_eigenvalue": float(eigenvalues.min()),
        "trace": float(np.trace(rho).real),
        "converged": bool(result.success),
        "optimizer_message": str(result.message),
        "negative_log_likelihood": float(result.fun),
        "iterations": int(result.nit),
    }
