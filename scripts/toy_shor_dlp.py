"""Exact small-instance Shor discrete-log Fourier-sampling simulation.

The modular-exponentiation oracle is evaluated classically to construct the
post-measurement coset state; the two-register QFT is simulated by a dense
DFT. This is an ideal algorithmic demonstration, not a compiled circuit,
physical QPU run, elliptic-curve attack, or Puzzle #71 oracle.
"""
from __future__ import annotations

import argparse
import cmath
import json
import math
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


def is_prime(value: int) -> bool:
    if not isinstance(value, int) or value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    divisor = 3
    while divisor * divisor <= value:
        if value % divisor == 0:
            return False
        divisor += 2
    return True


def multiplicative_order(base: int, modulus: int) -> int:
    if not is_prime(modulus):
        raise ValueError("modulus must be prime for this F_p^* demonstration")
    if not isinstance(base, int) or not 1 <= base < modulus:
        raise ValueError("base must be an integer in [1, modulus)")
    if math.gcd(base, modulus) != 1:
        raise ValueError("base must be invertible modulo modulus")
    value = 1
    for order in range(1, modulus + 1):
        value = value * base % modulus
        if value == 1:
            return order
    raise AssertionError("multiplicative order was not found within Euler bound")


def modular_dlp_oracle(a: int, b: int, base: int, target: int,
                       modulus: int) -> int:
    """Return base**a * target**(-b) modulo modulus."""
    inverse_target = pow(target, -1, modulus)
    return pow(base, a, modulus) * pow(inverse_target, b, modulus) % modulus


def sample_work_register_measurement(base: int, target: int, modulus: int,
                                     q: int, rng: random.Random) -> tuple[int, int, int]:
    a = rng.randrange(q)
    b = rng.randrange(q)
    measured = modular_dlp_oracle(a, b, base, target, modulus)
    return measured, a, b


def enumerate_measured_coset(base: int, target: int, modulus: int,
                              q: int, measured: int) -> list[tuple[int, int]]:
    """Classically enumerate input pairs consistent with one oracle output."""
    inverse_target = pow(target, -1, modulus)
    base_powers = [pow(base, a, modulus) for a in range(q)]
    inverse_target_powers = [pow(inverse_target, b, modulus) for b in range(q)]
    return [
        (a, b)
        for a, base_value in enumerate(base_powers)
        for b, inverse_value in enumerate(inverse_target_powers)
        if base_value * inverse_value % modulus == measured
    ]


def inverse_qft2_probabilities(coset: Iterable[tuple[int, int]], q: int) -> list[float]:
    """Return ideal two-register Fourier probabilities by a separable dense DFT.

    This operates on a sparse coset state. It deliberately does not synthesize
    a gate-level QFT circuit.
    """
    points = list(coset)
    if q < 2 or not points:
        raise ValueError("q must be >= 2 and coset must be nonempty")
    if any(not (0 <= a < q and 0 <= b < q) for a, b in points):
        raise ValueError("coset coordinate outside Q x Q")
    if len(set(points)) != len(points):
        raise ValueError("coset contains duplicate coordinates")

    amplitude = 1.0 / math.sqrt(len(points))
    state = [[0j for _ in range(q)] for _ in range(q)]
    for a, b in points:
        state[a][b] = complex(amplitude, 0.0)

    twiddle = [
        [cmath.exp(-2j * math.pi * frequency * value / q)
         for value in range(q)]
        for frequency in range(q)
    ]
    first = [[0j for _ in range(q)] for _ in range(q)]
    scale = math.sqrt(q)
    for a in range(q):
        nonzero = [(b, value) for b, value in enumerate(state[a]) if value]
        for frequency in range(q):
            weights = twiddle[frequency]
            first[a][frequency] = sum(value * weights[b] for b, value in nonzero) / scale

    probabilities = [0.0] * (q * q)
    for second_frequency in range(q):
        for first_frequency in range(q):
            weights = twiddle[first_frequency]
            value = sum(first[a][second_frequency] * weights[a] for a in range(q)) / scale
            probability = value.real * value.real + value.imag * value.imag
            probabilities[first_frequency * q + second_frequency] = (
                0.0 if probability < 1e-24 else probability
            )

    total = math.fsum(probabilities)
    if not math.isclose(total, 1.0, rel_tol=1e-9, abs_tol=1e-9):
        raise ArithmeticError(f"Fourier probability mass is {total}, not 1")
    return [probability / total for probability in probabilities]


def recover_log_from_samples(samples: Iterable[tuple[int, int]],
                             q: int, order: int) -> tuple[int | None, list[int]]:
    """Recover x from exact peaks using modular inversion, never candidate search."""
    if order < 2 or q % order:
        raise ValueError("q must be divisible by the known toy group order")
    scale = q // order
    recovered = []
    for first_frequency, second_frequency in samples:
        if not (0 <= first_frequency < q and 0 <= second_frequency < q):
            raise ValueError("Fourier sample outside register range")
        if first_frequency % scale or second_frequency % scale:
            continue
        j = (first_frequency // scale) % order
        m = (second_frequency // scale) % order
        if math.gcd(j, order) != 1:
            continue
        recovered.append((-m * pow(j, -1, order)) % order)
    if not recovered or len(set(recovered)) != 1:
        return None, recovered
    return recovered[0], recovered


def simulate_toy_shor_dlp(*, modulus: int = 17, base: int = 3,
                          known_logarithm: int = 5, q: int = 256,
                          shots: int = 8, seed: int = 20261128) -> dict:
    if not isinstance(known_logarithm, int) or known_logarithm < 0:
        raise ValueError("known_logarithm must be a nonnegative integer")
    if not isinstance(shots, int) or shots < 1:
        raise ValueError("shots must be an integer >= 1")
    if not isinstance(q, int) or q < 2 or q & (q - 1):
        raise ValueError("q must be a power of two >= 2")
    if not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    target = pow(base, known_logarithm, modulus)
    order = multiplicative_order(base, modulus)
    if order < 2:
        raise ValueError("base must have multiplicative order >= 2")
    if known_logarithm >= order:
        raise ValueError("known_logarithm must be reduced modulo the base order")
    if q < order * order or q % order:
        raise ValueError("toy QFT size must be >= order^2 and divisible by order")

    rng = random.Random(seed)
    measured_output, measured_a, measured_b = sample_work_register_measurement(
        base, target, modulus, q, rng
    )
    coset = enumerate_measured_coset(base, target, modulus, q, measured_output)
    expected_coset_size = q * q // order
    if len(coset) != expected_coset_size:
        raise ArithmeticError("measured coset has an unexpected size")

    probabilities = inverse_qft2_probabilities(coset, q)
    population = [(a, b) for a in range(q) for b in range(q)]
    samples = rng.choices(population, weights=probabilities, k=shots)
    recovered_log, valid_recoveries = recover_log_from_samples(samples, q, order)
    peaks = [
        {"first": index // q, "second": index % q, "probability": probability}
        for index, probability in enumerate(probabilities)
        if probability > 1e-12
    ]
    return {
        "schema_version": 1,
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "classification": "ideal exact Fourier-sampling simulation with a classically evaluated toy modular-exponentiation oracle; not a compiled Shor circuit or QPU result",
        "problem": {
            "group": f"multiplicative subgroup of F_{modulus}^*",
            "modulus": modulus,
            "base": base,
            "public_target": target,
            "known_toy_logarithm_for_validation": known_logarithm,
            "base_order": order,
        },
        "algorithm": {
            "oracle": "f(a,b)=base^a * target^(-b) mod modulus",
            "qft_register_size": q,
            "exponent_register_qubits_each": q.bit_length() - 1,
            "output_register_qubits": modulus.bit_length(),
            "total_state_register_qubits": 2 * (q.bit_length() - 1) + modulus.bit_length(),
            "qft_method": "two separable dense inverse-DFT transforms on the measured coset state",
            "oracle_method": "classical modular exponentiation table used to construct the post-measurement coset; no reversible oracle circuit synthesized",
            "measured_output_value": measured_output,
            "measurement_seed_input_pair": [measured_a, measured_b],
            "measured_coset_size": len(coset),
            "expected_coset_size": expected_coset_size,
            "output_measurement_probability": 1.0 / order,
            "fourier_peak_count": len(peaks),
            "fourier_peak_probability_sum": math.fsum(item["probability"] for item in peaks),
            "fourier_peaks": peaks,
            "samples": [{"first": a, "second": b} for a, b in samples],
            "shots": shots,
            "valid_modular_inverse_recoveries": valid_recoveries,
            "recovered_toy_logarithm": recovered_log,
        },
        "verification": {
            "probability_mass_normalized": True,
            "all_peaks_satisfy_period_lattice": all(
                (item["first"] * known_logarithm + item["second"]) % q == 0
                and item["first"] % (q // order) == 0
                for item in peaks
            ),
            "toy_logarithm_recovered_without_candidate_search": recovered_log == known_logarithm,
            "classical_verification": pow(base, recovered_log, modulus) == target if recovered_log is not None else False,
        },
        "limitations": [
            "This is a multiplicative-group F_17 toy discrete logarithm, not elliptic-curve ECDLP.",
            "The group order is known from the small public toy group, and Q is chosen from the public upper bound so the toy order divides Q; this makes Fourier peaks exact.",
            "The modular-exponentiation oracle is evaluated classically to construct the coset; no reversible arithmetic circuit is built or resource-counted.",
            "The QFT is an exact dense numerical DFT, not a gate-level QFT circuit or noisy hardware simulation.",
            "The example validates period-lattice sampling and modular-inverse post-processing only; it does not estimate cryptographic-scale Shor resources or solve Puzzle #71.",
        ],
        "safety": {
            "real_cryptographic_private_key_or_candidate_scalar_search_performed": False,
            "real_private_key_material_generated_or_stored": False,
            "bitcoin_transactions_constructed_or_signed": False,
            "physical_qpu_jobs_submitted": False,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports/toy_shor_dlp.json"))
    parser.add_argument("--shots", type=int, default=8)
    parser.add_argument("--seed", type=int, default=20261128)
    args = parser.parse_args()
    report = simulate_toy_shor_dlp(shots=args.shots, seed=args.seed)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
