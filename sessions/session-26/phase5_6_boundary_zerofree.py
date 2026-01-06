"""
Session 26 Phase 5-6: Boundary Behavior and Zero-Free Regions

Can the behavior at boundaries (σ → 0, σ → 1) or known zero-free regions
help prove that minimum is at σ = 1/2?
"""

import numpy as np
import mpmath
from mpmath import mp, mpc, mpf, gamma as mpgamma, zeta as mpzeta, pi as mppi, log as mplog
import warnings
warnings.filterwarnings('ignore')

mp.dps = 50

def xi(s):
    """Compute ξ(s)."""
    s = mpc(s)
    if abs(s) < 1e-10 or abs(s - 1) < 1e-10:
        return mpf('0.5')
    half_s = s / 2
    return mpf('0.5') * s * (s - 1) * mppi**(-half_s) * mpgamma(half_s) * mpzeta(s)

def abs_xi(sigma, t):
    """Compute |ξ(σ+it)|."""
    return float(abs(xi(mpc(sigma, t))))

print("="*70)
print("SESSION 26 PHASE 5-6: BOUNDARY BEHAVIOR & ZERO-FREE REGIONS")
print("="*70)

# =============================================================================
# PHASE 5: BOUNDARY BEHAVIOR
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 5: BOUNDARY BEHAVIOR ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Question: As σ → 0 or σ → 1, does |ξ(σ+it)| → ∞?
If yes, and σ=1/2 is the only interior critical point, then σ=1/2 is min.

The ξ function asymptotics:
  ξ(s) = (1/2)s(s-1)π^(-s/2)Γ(s/2)ζ(s)

Key components as σ → 0⁺:
  - s(s-1) → 0·(-1) → 0 (but slow)
  - π^(-s/2) → π^0 → 1
  - Γ(s/2) → Γ(0⁺) → ∞ (pole!)
  - ζ(s) → ζ(0) = -1/2

Key components as σ → 1⁻:
  - s(s-1) → 1·0 → 0
  - ζ(s) → ζ(1) → ∞ (pole!)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("Numerical tests of boundary behavior:\n")

# Test at different t values
test_ts = [10, 20, 50, 100]

for t in test_ts:
    print(f"t = {t}:")

    # Near σ = 0
    for sigma in [0.5, 0.2, 0.1, 0.05, 0.02, 0.01]:
        val = abs_xi(sigma, t)
        print(f"  σ = {sigma:.2f}: |ξ| = {val:.4e}")
    print()

print("""
Observation:
  As σ → 0⁺, |ξ(σ+it)| does NOT necessarily → ∞!
  The factor s(s-1) has a zero at s=0, which can cancel the Γ pole.

Let's check the behavior more carefully...
""")

# Detailed analysis near σ = 0
print("\nDetailed analysis near σ = 0 (t = 50):\n")
t = 50
sigmas_near_zero = np.logspace(-3, -0.3, 20)

values = []
for sigma in sigmas_near_zero:
    val = abs_xi(sigma, t)
    values.append(val)
    print(f"  σ = {sigma:.6f}: |ξ| = {val:.6e}")

is_increasing = all(values[i] < values[i+1] for i in range(len(values)-1))
print(f"\nMonotonic increasing toward σ=0? {is_increasing}")

# =============================================================================
# PHASE 5B: Behavior at σ → 0 and σ → 1
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 5B: LIMITING BEHAVIOR ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The functional equation ξ(s) = ξ(1-s) means:
  |ξ(σ+it)| = |ξ((1-σ)+it)|

So behavior at σ = ε equals behavior at σ = 1-ε.

Key fact: ξ(0) = ξ(1) = 1/2 (finite!)

For complex s = σ + it with t ≠ 0:
  ξ(s) is entire (no poles or essential singularities)
  Therefore |ξ(σ+it)| is bounded in any compact region

The critical strip (0 ≤ σ ≤ 1) contains ALL interesting behavior.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("Testing edge behavior for various t:\n")

for t in [1, 10, 50, 100]:
    val_0 = abs_xi(0.001, t)
    val_half = abs_xi(0.5, t)
    val_1 = abs_xi(0.999, t)

    print(f"t = {t:3d}:")
    print(f"  |ξ(0.001+it)| = {val_0:.4e}")
    print(f"  |ξ(0.5+it)|   = {val_half:.4e}")
    print(f"  |ξ(0.999+it)| = {val_1:.4e}")
    print(f"  Ratio edge/center: {val_0/val_half:.2f}")
    print()

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CONCLUSION FROM BOUNDARY ANALYSIS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. |ξ(σ+it)| does NOT blow up at σ → 0 or σ → 1
2. The function is bounded in the critical strip
3. Boundary behavior alone CANNOT force minimum at σ = 1/2
4. We need interior structure (zeros) to determine minima

VERDICT: Boundary behavior does NOT help prove RH.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# =============================================================================
# PHASE 6: ZERO-FREE REGIONS
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 6: ZERO-FREE REGIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

De la Vallée Poussin (1899):
  ζ(s) ≠ 0 for σ > 1 - c/(log|t|)

where c > 0 is an absolute constant.

By functional equation, this gives:
  ζ(s) ≠ 0 for σ < c/(log|t|)

Current best constant (Korobov-Vinogradov):
  σ > 1 - c/(log|t|)^(2/3)(log log|t|)^(1/3)

Question: Can zero-free regions help?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

def zero_free_boundary(t, c=0.05):
    """Classical zero-free region boundary."""
    if abs(t) < 3:
        return 0.9  # Avoid log issues
    return 1 - c / np.log(abs(t))

print("Zero-free region boundaries (classical):\n")
print("  t        Zero-free for σ >    (and σ < 1-bound)")
print("-" * 50)

for t in [10, 100, 1000, 10000, 100000, 1000000]:
    bound = zero_free_boundary(t)
    print(f"  {t:>7d}        {bound:.6f}              {1-bound:.6f}")

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ANALYSIS: WHY ZERO-FREE REGIONS DON'T HELP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The zero-free region only excludes zeros near σ = 0 and σ = 1.

For example, at t = 1,000,000:
  - Zero-free for σ > 0.9964 or σ < 0.0036
  - The region 0.0036 < σ < 0.9964 is NOT excluded!
  - In particular, σ = 0.51 is perfectly possible

Gap: The zero-free region never reaches σ = 1/2

To prove RH via zero-free regions, we would need:
  "σ > 1/2 - ε" is zero-free for all ε > 0

No existing method achieves this!

The best known results only give:
  σ > 1 - c/(log t)^α  for α < 1

This NEVER reaches σ = 1/2, no matter how large t gets.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# =============================================================================
# CAN ZERO-FREE REGIONS AFFECT MINIMUM LOCATION?
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
QUESTION: Does "no zeros in region" → "minimum not in region"?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

If there are no zeros in σ > 0.99, does this mean:
  "minimum is not in σ > 0.99"?

Analysis:
  - Zeros give absolute minima (|ξ| = 0)
  - No zeros → |ξ| > 0 in the region
  - But |ξ| could still have a local minimum > 0 in the region!

Wait... but for GLOBAL minimum:
  - If zeros exist at σ = 1/2, they give |ξ| = 0 there
  - In zero-free regions, |ξ| > 0
  - So zero-free regions CANNOT contain the global minimum!

This gives us:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("""
LEMMA (Partial Result):

At heights t = γ where a zero exists at σ = 1/2:
  |ξ(1/2 + iγ)| = 0

In zero-free regions (σ > 1 - c/log|t| or σ < c/log|t|):
  |ξ(σ + iγ)| > 0

Therefore: The global minimum at t = γ is NOT in the zero-free region.

But this only works at zero heights!
For generic t (not at zero height), |ξ| > 0 everywhere.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# Numerical verification
print("\nNumerical verification:")

zeros = [float(mpmath.zetazero(k).imag) for k in range(1, 6)]

for i, gamma in enumerate(zeros, 1):
    val_half = abs_xi(0.5, gamma)
    val_95 = abs_xi(0.95, gamma)
    val_05 = abs_xi(0.05, gamma)

    print(f"\nZero #{i} at γ = {gamma:.4f}:")
    print(f"  |ξ(0.5 + iγ)| = {val_half:.6e}  (should be ~0)")
    print(f"  |ξ(0.95 + iγ)| = {val_95:.6e}  (> 0)")
    print(f"  |ξ(0.05 + iγ)| = {val_05:.6e}  (> 0)")

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FINAL CONCLUSION - PHASE 5-6
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PHASE 5 (Boundary behavior):
  - |ξ| is bounded at σ → 0 and σ → 1
  - No boundary blow-up to force minimum at center
  - CANNOT prove min at 1/2

PHASE 6 (Zero-free regions):
  - Exclude only σ near 0 and 1
  - Never reach σ = 1/2
  - At zero heights, confirm min is where zeros are (at σ=1/2 if RH)
  - But this is CONDITIONAL on knowing zeros are at 1/2

Neither approach escapes the circularity.

VERDICT: Boundary and zero-free analysis do NOT prove RH.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("PHASE 5-6 COMPLETE")
    print("="*70)
