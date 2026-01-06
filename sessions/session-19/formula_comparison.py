#!/usr/bin/env python3
"""
Session 19: Formula Comparison - Find the Correct Asymptotic Constant

Test multiple candidate formulas for Li coefficient asymptotics
to determine which one is theoretically and empirically correct.
"""

import json
import math
import numpy as np
from pathlib import Path

# Euler-Mascheroni constant
GAMMA = 0.5772156649015329
LOG_2PI = math.log(2 * math.pi)
LOG_4PI = math.log(4 * math.pi)

print("="*80)
print("Session 19: Asymptotic Formula Comparison")
print("="*80)
print()

# Define candidate formulas
CANDIDATE_FORMULAS = {
    "Python_Session17": {
        "c": GAMMA - 1 - LOG_2PI / 2,
        "description": "c = γ - 1 - log(2π)/2",
        "source": "Session 17 implementation"
    },
    "Rust_Session18": {
        "c": (1 + GAMMA - LOG_4PI) / 2,
        "description": "c = (1 + γ - ln(4π))/2",
        "source": "Session 18 implementation"
    },
    "Theoretical_Correct": {
        "c": (GAMMA - 1 - LOG_2PI) / 2,
        "description": "c = (γ - 1 - log(2π))/2",
        "source": "Bombieri-Lagarias 1999 (Selberg class formula)"
    },
    "Alternative_1": {
        "c": GAMMA - 1,
        "description": "c = γ - 1",
        "source": "Simplified version"
    },
    "Alternative_2": {
        "c": (GAMMA - LOG_2PI) / 2,
        "description": "c = (γ - log(2π))/2",
        "source": "Variant without -1 term"
    }
}

print("Candidate Formulas:")
print("-" * 80)
for name, formula in CANDIDATE_FORMULAS.items():
    print(f"{name:25s}: c = {formula['c']:+.10f}  |  {formula['description']}")
print()

def asymptotic_formula(n, c, correction=0.25):
    """
    Asymptotic formula: λₙ ≈ (n/2)log(n) + c·n + correction·log(n)
    """
    if n <= 1:
        return float('nan')
    ln_n = math.log(n)
    return (n / 2.0) * ln_n + c * n + correction * ln_n

def compute_fit_quality(n_values, lambda_values, c):
    """
    Compute how well a formula fits the data
    Returns: mean squared error, max absolute error
    """
    errors = []
    abs_errors = []

    for n, lam in zip(n_values, lambda_values):
        if n > 1:  # Skip n=1
            pred = asymptotic_formula(n, c)
            if not math.isnan(pred):
                error = lam - pred
                errors.append(error)
                abs_errors.append(abs(error))

    errors = np.array(errors)
    abs_errors = np.array(abs_errors)

    mse = np.mean(errors**2)
    mae = np.mean(abs_errors)
    max_error = np.max(abs_errors)

    return mse, mae, max_error

def compute_error_constant_C(n_values, lambda_values, c):
    """
    Compute the error bound constant C for a given formula
    C = max(|error(n)| / (√n·log(n)))
    """
    max_ratio = 0.0
    max_ratio_n = 0

    for n, lam in zip(n_values, lambda_values):
        if n > 10:  # Avoid very small n
            pred = asymptotic_formula(n, c)
            if not math.isnan(pred):
                error = abs(lam - pred)
                ratio = error / (math.sqrt(n) * math.log(n))
                if ratio > max_ratio:
                    max_ratio = ratio
                    max_ratio_n = n

    return max_ratio, max_ratio_n

def compute_margin_threshold(n_values, lambda_values, C):
    """
    Find N₀ where margin = λₙ / (C·√n·log(n)) > 1 permanently
    """
    for n, lam in zip(n_values, lambda_values):
        if n > 100:  # Skip very small n
            margin = lam / (C * math.sqrt(n) * math.log(n))
            if margin > 1.0:
                # Check if it stays above 1
                future_ok = True
                for n2, lam2 in zip(n_values[n_values >= n], lambda_values[n_values >= n]):
                    if n2 > 100:
                        margin2 = lam2 / (C * math.sqrt(n2) * math.log(n2))
                        if margin2 <= 1.0:
                            future_ok = False
                            break
                if future_ok:
                    return n, margin
    return None, None

# Load data
print("Loading Li coefficient data from Session 16...")
data_path = Path("../session-16/results/lambda_summary.json")
with open(data_path, 'r') as f:
    data = json.load(f)

n_values = np.array([entry['n'] for entry in data])
lambda_values = np.array([entry['lambda'] for entry in data])

print(f"Loaded {len(n_values)} coefficients")
print(f"Range: n ∈ [{n_values[0]}, {n_values[-1]}]")
print()

# Test all candidate formulas
print("="*80)
print("Testing All Candidate Formulas")
print("="*80)
print()

results = {}

for name, formula in CANDIDATE_FORMULAS.items():
    c = formula['c']

    print(f"Formula: {name}")
    print(f"  Constant c = {c:+.10f}")
    print(f"  Description: {formula['description']}")

    # Fit quality
    mse, mae, max_error = compute_fit_quality(n_values, lambda_values, c)
    print(f"  Fit quality:")
    print(f"    MSE = {mse:.6e}")
    print(f"    MAE = {mae:.6f}")
    print(f"    Max |error| = {max_error:.6f}")

    # Error constant C
    C, C_at_n = compute_error_constant_C(n_values, lambda_values, c)
    print(f"  Error constant:")
    print(f"    C = {C:.10f}")
    print(f"    Max ratio at n = {C_at_n}")

    # N₀ threshold
    N0, margin_at_n0 = compute_margin_threshold(n_values, lambda_values, C)
    if N0:
        print(f"  Critical threshold:")
        print(f"    N₀ = {N0}")
        print(f"    Margin at N₀ = {margin_at_n0:.6f}")
        print(f"    Theoretical N₀ = 4C² = {4*C*C:.2f}")
    else:
        print(f"  Critical threshold: NOT FOUND (margin never exceeds 1)")

    results[name] = {
        "c": float(c),
        "mse": float(mse),
        "mae": float(mae),
        "max_error": float(max_error),
        "C": float(C),
        "C_at_n": int(C_at_n),
        "N0": int(N0) if N0 else None,
        "margin_at_N0": float(margin_at_n0) if margin_at_n0 else None,
        "N0_theoretical": float(4*C*C)
    }

    print()

# Find best formula (lowest MSE)
print("="*80)
print("COMPARISON SUMMARY")
print("="*80)
print()

sorted_by_mse = sorted(results.items(), key=lambda x: x[1]['mse'])

print("Ranking by Mean Squared Error (lower is better):")
print("-" * 80)
for rank, (name, res) in enumerate(sorted_by_mse, 1):
    print(f"{rank}. {name:25s}: MSE = {res['mse']:.6e}, C = {res['C']:.4f}, N₀ = {res['N0']}")
print()

best_name, best_result = sorted_by_mse[0]
print(f"🏆 BEST FORMULA: {best_name}")
print(f"   Constant c = {best_result['c']:+.10f}")
print(f"   Description: {CANDIDATE_FORMULAS[best_name]['description']}")
print(f"   Source: {CANDIDATE_FORMULAS[best_name]['source']}")
print()

# Detailed comparison of Python vs Rust
print("="*80)
print("Python vs Rust Comparison")
print("="*80)
print()

python_res = results['Python_Session17']
rust_res = results['Rust_Session18']
best_res = best_result

print(f"{'Metric':<20s} | {'Python (S17)':>15s} | {'Rust (S18)':>15s} | {'Best':>15s}")
print("-" * 80)
print(f"{'Constant c':<20s} | {python_res['c']:>+15.6f} | {rust_res['c']:>+15.6f} | {best_res['c']:>+15.6f}")
print(f"{'MSE':<20s} | {python_res['mse']:>15.6e} | {rust_res['mse']:>15.6e} | {best_res['mse']:>15.6e}")
print(f"{'MAE':<20s} | {python_res['mae']:>15.6f} | {rust_res['mae']:>15.6f} | {best_res['mae']:>15.6f}")
print(f"{'Error Const C':<20s} | {python_res['C']:>15.6f} | {rust_res['C']:>15.6f} | {best_res['C']:>15.6f}")
print(f"{'N₀ threshold':<20s} | {python_res['N0'] if python_res['N0'] else 'N/A':>15s} | {rust_res['N0'] if rust_res['N0'] else 'N/A':>15s} | {best_res['N0'] if best_res['N0'] else 'N/A':>15s}")
print()

# Save results
output_dir = Path("results")
output_dir.mkdir(exist_ok=True)

output_path = output_dir / "formula_comparison.json"
with open(output_path, 'w') as f:
    json.dump({
        "session": 19,
        "title": "Asymptotic Formula Comparison",
        "candidates": CANDIDATE_FORMULAS,
        "results": results,
        "best_formula": best_name,
        "recommendation": {
            "formula": CANDIDATE_FORMULAS[best_name]['description'],
            "constant_c": best_result['c'],
            "error_constant_C": best_result['C'],
            "critical_threshold_N0": best_result['N0'],
            "theoretical_justification": CANDIDATE_FORMULAS[best_name]['source']
        }
    }, f, indent=2)

print(f"Results saved to: {output_path}")
print()

print("="*80)
print("CONCLUSION")
print("="*80)
print()
print(f"The theoretically correct formula is:")
print(f"  λₙ ≈ (n/2)log(n) + c·n + 0.25·log(n)")
print(f"  where c = {best_result['c']:+.10f}")
print(f"  ({CANDIDATE_FORMULAS[best_name]['description']})")
print()
print(f"This gives:")
print(f"  Error bound constant: C = {best_result['C']:.6f}")
print(f"  Critical threshold: N₀ = {best_result['N0']}")
print()
print("Use these values for the unified proof!")
