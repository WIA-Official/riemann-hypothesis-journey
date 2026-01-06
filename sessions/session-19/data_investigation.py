#!/usr/bin/env python3
"""
Investigate the actual growth rate of Li coefficients
"""

import json
import math
from pathlib import Path

print("="*80)
print("Data Investigation: True Growth Rate of λₙ")
print("="*80)
print()

# Load data
data_path = Path("../session-16/results/lambda_summary.json")
with open(data_path, 'r') as f:
    data = json.load(f)

# Extract values
n_values = [entry['n'] for entry in data]
lambda_values = [entry['lambda'] for entry in data]

print(f"Sample of actual Li coefficient values:")
print(f"{'n':>8s} | {'λₙ':>12s} | {'n·log(n)':>12s} | {'λₙ/(n·log(n))':>15s}")
print("-" * 65)

for entry in data:
    n = entry['n']
    lam = entry['lambda']

    if n in [1, 10, 100, 1000, 10000, 100000]:
        if n > 1:
            n_logn = n * math.log(n)
            ratio = lam / n_logn if n_logn > 0 else 0
            print(f"{n:8d} | {lam:12.4f} | {n_logn:12.0f} | {ratio:15.6f}")
        else:
            print(f"{n:8d} | {lam:12.4f} | {'N/A':>12s} | {'N/A':>15s}")

print()

# Try different growth models
print("="*80)
print("Testing Different Growth Models")
print("="*80)
print()

def test_model(name, model_func, n_test=100000):
    """Test how well a model fits"""
    entry = next((e for e in data if e['n'] == n_test), None)
    if not entry:
        return

    actual = entry['lambda']
    predicted = model_func(n_test)
    error = abs(actual - predicted)
    rel_error = error / actual * 100 if actual != 0 else float('inf')

    print(f"{name:30s}: Predicted = {predicted:12.2f}, Actual = {actual:12.2f}, Error = {rel_error:6.2f}%")

# Test various models
test_model("Model: n·log(n)", lambda n: n * math.log(n) if n > 1 else 0)
test_model("Model: 0.5·n·log(n)", lambda n: 0.5 * n * math.log(n) if n > 1 else 0)
test_model("Model: √n·log(n)", lambda n: math.sqrt(n) * math.log(n) if n > 1 else 0)
test_model("Model: n", lambda n: n)
test_model("Model: n/log(n)", lambda n: n / math.log(n) if n > 1 else 0)
test_model("Model: √n", lambda n: math.sqrt(n))
test_model("Model: log(n)²", lambda n: math.log(n)**2 if n > 1 else 0)
test_model("Model: n^0.4", lambda n: n**0.4)
test_model("Model: n^0.5·log(n)", lambda n: math.sqrt(n) * math.log(n) if n > 1 else 0)

print()

# Empirical power law fit
print("="*80)
print("Empirical Power Law Fit")
print("="*80)
print()

# Use log-log regression
import math

# Filter for n > 10 to avoid log issues
filtered_data = [(math.log(e['n']), math.log(e['lambda'])) for e in data if e['n'] > 10]

# Simple linear regression on log-log data
n_points = len(filtered_data)
sum_x = sum(x for x, y in filtered_data)
sum_y = sum(y for x, y in filtered_data)
sum_xx = sum(x*x for x, y in filtered_data)
sum_xy = sum(x*y for x, y in filtered_data)

slope = (n_points * sum_xy - sum_x * sum_y) / (n_points * sum_xx - sum_x * sum_x)
intercept = (sum_y - slope * sum_x) / n_points

print(f"Log-log fit: log(λₙ) = {intercept:.4f} + {slope:.4f}·log(n)")
print(f"Power law: λₙ ≈ {math.exp(intercept):.4f} · n^{slope:.4f}")
print()

# Test this model
A = math.exp(intercept)
alpha = slope

def empirical_model(n):
    return A * (n ** alpha)

print(f"Testing empirical model: λₙ ≈ {A:.4f} · n^{alpha:.4f}")
print()
print(f"{'n':>8s} | {'Actual λₙ':>12s} | {'Predicted':>12s} | {'Error %':>10s}")
print("-" * 50)
for n_test in [100, 1000, 10000, 50000, 100000]:
    entry = next((e for e in data if e['n'] == n_test), None)
    if entry:
        actual = entry['lambda']
        pred = empirical_model(n_test)
        error = abs(actual - pred) / actual * 100
        print(f"{n_test:8d} | {actual:12.4f} | {pred:12.4f} | {error:10.2f}%")

print()

# Check if this is actually ~ √n behavior
print("="*80)
print("CONCLUSION")
print("="*80)
print()

if 0.45 <= slope <= 0.55:
    print("✓ The Li coefficients grow approximately as λₙ ~ √n (power ≈ 0.5)")
    print()
    print("This means the theoretical formula λₙ ~ (n/2)log(n) is WRONG for this data!")
    print()
    print("Possible explanations:")
    print("  1. The data represents a different quantity (not standard Li coefficients)")
    print("  2. Different normalization or definition is used")
    print("  3. Numerical computation error in Session 16")
    print()
    print("Action required: Verify the definition and computation of Li coefficients")
else:
    print(f"The Li coefficients grow as λₙ ~ n^{slope:.4f}")
    print(f"This differs from the expected (n/2)log(n) behavior")
