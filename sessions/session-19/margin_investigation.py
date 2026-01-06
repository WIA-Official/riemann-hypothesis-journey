#!/usr/bin/env python3
"""
Investigate why margins don't exceed 1
"""

import json
import math
from pathlib import Path

# Constants
GAMMA = 0.5772156649015329
LOG_2PI = math.log(2 * math.pi)

# Best formula from previous analysis
c_best = GAMMA - 1 - LOG_2PI / 2
C_best = 120.701349

print("="*80)
print("Margin Investigation")
print("="*80)
print()

def asymptotic_formula(n, c):
    if n <= 1:
        return float('nan')
    ln_n = math.log(n)
    return (n / 2.0) * ln_n + c * n + 0.25 * ln_n

def compute_margin(lambda_n, n, C):
    if n <= 1:
        return float('inf')
    return lambda_n / (C * math.sqrt(n) * math.log(n))

# Load data
data_path = Path("../session-16/results/lambda_summary.json")
with open(data_path, 'r') as f:
    data = json.load(f)

print(f"Testing with c = {c_best:.10f}")
print(f"Testing with C = {C_best:.10f}")
print()

# Check margins at key points
test_points = [1000, 5000, 10000, 20000, 30000, 40000, 50000, 60000, 70000, 80000, 90000, 100000]

print(f"{'n':>8s} | {'λₙ':>12s} | {'Asymptotic':>12s} | {'Error':>12s} | {'C√n·ln(n)':>12s} | {'Margin':>10s}")
print("-" * 85)

max_margin = 0.0
max_margin_n = 0

for entry in data:
    n = entry['n']
    lam = entry['lambda']

    if n in test_points:
        asym = asymptotic_formula(n, c_best)
        error = abs(lam - asym) if not math.isnan(asym) else float('inf')
        error_bound = C_best * math.sqrt(n) * math.log(n)
        margin = compute_margin(lam, n, C_best)

        print(f"{n:8d} | {lam:12.4f} | {asym:12.4f} | {error:12.4f} | {error_bound:12.4f} | {margin:10.6f}")

        if margin > max_margin and n > 1:
            max_margin = margin
            max_margin_n = n

print()
print(f"Maximum margin: {max_margin:.6f} at n = {max_margin_n}")
print(f"Theoretical N₀ = 4C² = {4 * C_best**2:.0f}")
print()

# Analyze the asymptotic behavior
print("="*80)
print("Asymptotic Analysis")
print("="*80)
print()

print("For large n:")
print(f"  λₙ ~ (n/2)·log(n) + c·n")
print(f"  Main term: (n/2)·log(n) ~ {100000/2 * math.log(100000):.0f} at n=100000")
print(f"  Linear term: c·n ~ {c_best * 100000:.0f} at n=100000")
print()

print("Margin behavior:")
print(f"  margin(n) = λₙ / (C·√n·log(n))")
print(f"  For large n: margin(n) ~ [(n/2)·log(n)] / [C·√n·log(n)]")
print(f"                         ~ (√n)/(2C)")
print(f"                         ~ √n / {2*C_best:.2f}")
print()

print("Testing this approximation:")
for n in [10000, 50000, 100000, 500000, 1000000]:
    theoretical_margin = math.sqrt(n) / (2 * C_best)
    print(f"  n = {n:>10,}: margin ~ √n/(2C) = {theoretical_margin:.6f}")
print()

# Find where margin would exceed 1
n_crossover = (2 * C_best) ** 2
print(f"Margin > 1 when: √n > 2C")
print(f"                 n > (2C)² = {n_crossover:.0f}")
print()

print("CONCLUSION:")
print("="*80)
print(f"The margin approaches 1 from below, reaching it around n ≈ {n_crossover:.0f}")
print(f"Our data only goes to n = 100,000, which is {'BELOW' if 100000 < n_crossover else 'ABOVE'} this threshold!")
print()

if 100000 < n_crossover:
    print("⚠ WARNING: We need more data points beyond n = 100,000 to see margin > 1!")
    print(f"   We need at least n > {n_crossover:.0f} to establish the asymptotic proof.")
else:
    print("✓ Our data range is sufficient to demonstrate margin > 1")
