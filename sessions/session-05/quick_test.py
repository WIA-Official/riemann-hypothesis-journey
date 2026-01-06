"""Quick test with 2000 zeros"""
import numpy as np
from mpmath import zetazero, mp

mp.dps = 50

print("Computing 2000 Riemann zeros...")
zeros = []
for i in range(1, 2001):
    if i % 200 == 0:
        print(f"  {i}/2000")
    zeros.append(float(zetazero(i).imag))

zeros = np.array(zeros)
print(f"✓ Computed {len(zeros)} zeros")

# Normalize
normalized = zeros * np.log(zeros) / (2 * np.pi)
spacings = np.diff(normalized)
mean_spacing = np.mean(spacings)

print(f"\nInitial normalization:")
print(f"  Mean spacing: {mean_spacing:.6f}")

# Rescale
normalized_corrected = normalized / mean_spacing
spacings_corrected = np.diff(normalized_corrected)

print(f"\nCorrected:")
print(f"  Mean spacing: {np.mean(spacings_corrected):.10f}")

# Consecutive correlation
s1 = spacings_corrected[:-1]
s2 = spacings_corrected[1:]
rho = np.corrcoef(s1, s2)[0, 1]

print(f"\nConsecutive correlation:")
print(f"  ρ = {rho:.6f}")

if rho < 0:
    print("  → NEGATIVE (Zigzag!)")
else:
    print("  → POSITIVE")
