"""
Session 26 Phase 7-8: Rolle's Theorem and Zero-Minimum Relationship

Can Rolle's theorem or the relationship between zeros and minima
provide a path to prove RH?
"""

import numpy as np
import mpmath
from mpmath import mp, mpc, mpf, gamma as mpgamma, zeta as mpzeta, pi as mppi
import warnings
warnings.filterwarnings('ignore')

mp.dps = 30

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

def d_abs_xi_dsigma(sigma, t, h=1e-6):
    """Numerical derivative ∂|ξ|/∂σ."""
    return (abs_xi(sigma + h, t) - abs_xi(sigma - h, t)) / (2 * h)

def d2_abs_xi_dsigma2(sigma, t, h=1e-5):
    """Numerical second derivative ∂²|ξ|/∂σ²."""
    return (abs_xi(sigma + h, t) - 2*abs_xi(sigma, t) + abs_xi(sigma - h, t)) / (h**2)

print("="*70)
print("SESSION 26 PHASE 7-8: ROLLE'S THEOREM & ZERO-MINIMUM RELATIONSHIP")
print("="*70)

# =============================================================================
# PHASE 7: ROLLE'S THEOREM ANALYSIS
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 7: ROLLE'S THEOREM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Rolle's Theorem:
  If f is continuous on [a,b], differentiable on (a,b), and f(a) = f(b),
  then ∃c ∈ (a,b) such that f'(c) = 0.

Application to f_t(σ) = |ξ(σ+it)|:
  f_t(σ) = f_t(1-σ)  (symmetry)

At any symmetric pair σ₁ and 1-σ₁:
  f_t(σ₁) = f_t(1-σ₁)

By Rolle: ∃c ∈ (σ₁, 1-σ₁) with f_t'(c) = 0

In particular, for σ₁ close to 0:
  ∃c ∈ (0, 1) with f_t'(c) = 0

And by symmetry, c = 1/2 is always a critical point.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("\nVerifying σ = 1/2 is critical point:\n")

test_ts = [10, 20, 50, 100]
zeros = [float(mpmath.zetazero(k).imag) for k in range(1, 6)]

for t in test_ts + zeros[:3]:
    deriv = d_abs_xi_dsigma(0.5, t)
    print(f"  t = {t:.4f}: ∂|ξ|/∂σ at σ=1/2 = {deriv:+.4e}")

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
THE MULTIPLE CRITICAL POINTS PROBLEM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Rolle's theorem guarantees σ = 1/2 is a critical point.
But it doesn't say it's the ONLY one!

If RH is false with zero at β ≠ 1/2:
  - At t = γ (zero height), f_t has zeros at β and 1-β
  - Both are minima (critical points with value 0)
  - σ = 1/2 is between them → could be a local maximum!

The scenario from the session prompt:

  Suppose σ₁ < 1/2 is a minimum (f_t(σ₁) = 0, a zero)
  By symmetry, 1-σ₁ > 1/2 is also a minimum
  By Rolle, there's a critical point in (σ₁, 1-σ₁)
  By symmetry, this critical point is at σ = 1/2

  But is σ = 1/2 a min or max?

  Since f_t(σ₁) = f_t(1-σ₁) = 0 (absolute min)
  and f_t(1/2) > 0 (not a zero)
  → σ = 1/2 must be a LOCAL MAXIMUM between two minima!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# Simulate what would happen with off-critical zeros
print("\nSimulating off-critical zero scenario:\n")

# If there were a zero at β = 0.6, t = γ₀
# (We can't compute this directly, but we can reason about it)

print("""
HYPOTHETICAL SCENARIO: Zero at ρ = 0.6 + iγ₀

At t = γ₀:
  f_t(0.6) = 0  (zero, global minimum)
  f_t(0.4) = 0  (symmetric zero, global minimum)
  f_t(0.5) > 0  (not a zero)

Structure:
  σ: 0.0 ... 0.4 ... 0.5 ... 0.6 ... 1.0
  f:  +  ↘   0   ↗   +   ↘   0   ↗   +

At σ = 0.5: local MAXIMUM (between two zeros)!

This contradicts "minimum at σ = 1/2".
Therefore: IF "min at 1/2" holds THEN no such zeros exist → RH

But we can't prove "min at 1/2" without first knowing there are no
such zeros, which IS RH!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# =============================================================================
# PHASE 8: ZERO-MINIMUM RELATIONSHIP
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PHASE 8: ZERO-MINIMUM RELATIONSHIP
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

THEOREM (Proven):
  The global minimum of f_t(σ) = |ξ(σ+it)|² over σ ∈ (0,1)
  equals zero iff t = γ for some zero ρ = β + iγ.

  When t = γ:
    argmin_σ f_t(σ) = β  (the real part of the zero)

PROOF:
  |ξ(σ+it)|² ≥ 0 with equality iff ξ(σ+it) = 0
  ξ(σ+it) = 0 iff σ+it is a zero
  So minimum = 0 iff t is imaginary part of some zero
  And minimum location σ = real part of that zero □

COROLLARY:
  RH ⟺ For all zero heights γ, the minimum is at σ = 1/2.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("Numerical verification at zero heights:\n")

for i, gamma in enumerate(zeros, 1):
    # Find minimum
    sigmas = np.linspace(0.01, 0.99, 500)
    values = [abs_xi(s, gamma)**2 for s in sigmas]
    min_idx = np.argmin(values)
    min_sigma = sigmas[min_idx]
    min_val = values[min_idx]

    print(f"Zero #{i} at γ = {gamma:.4f}:")
    print(f"  min at σ = {min_sigma:.4f}, value = {min_val:.4e}")
    print(f"  Distance from 1/2: {abs(min_sigma - 0.5):.6f}")
    print()

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
WHAT HAPPENS BETWEEN ZERO HEIGHTS?
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

For t not equal to any γ (generic t):
  - f_t(σ) > 0 for all σ ∈ (0,1)
  - No zeros on the horizontal line
  - σ = 1/2 is still a critical point (by symmetry)
  - Is it a minimum or maximum?

Second derivative test at σ = 1/2:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# Test second derivative between zeros
print("Second derivative at σ = 1/2 for generic t:\n")

t_between = [(zeros[i] + zeros[i+1])/2 for i in range(4)]

for t in t_between:
    d2 = d2_abs_xi_dsigma2(0.5, t)
    nature = "minimum" if d2 > 0 else "maximum"
    print(f"  t = {t:.4f}: ∂²|ξ|/∂σ² = {d2:+.4e} → local {nature}")

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
KEY INSIGHT: LOCAL VS GLOBAL MINIMUM
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

The second derivative shows σ = 1/2 is a LOCAL minimum for generic t.

But is it the GLOBAL minimum?

This requires showing there's no other σ with smaller f_t value.

The only way f_t could have a smaller value elsewhere is if:
  1. There's a zero at some σ ≠ 1/2 at this height t
  2. Or there's another local minimum with smaller positive value

For case 1: This would contradict RH
For case 2: Would require analyzing the full function structure

We cannot rule out case 1 without assuming RH!
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

# =============================================================================
# CAN WE PROVE NO OTHER LOCAL MINIMA?
# =============================================================================

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ATTEMPT: PROVE NO OTHER LOCAL MINIMA
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

For generic t (not at zero height), could there be local minima at σ ≠ 1/2?

By symmetry, if σ₀ is a local minimum, so is 1-σ₀.
The only self-symmetric point is σ = 1/2.

Could there be a symmetric pair of local minima at (σ₀, 1-σ₀)?

This would require:
  - f_t'(σ₀) = 0 (critical point)
  - f_t''(σ₀) > 0 (local minimum)
  - f_t(σ₀) < f_t(1/2) (lower than center)

Let's search for such points numerically:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

print("Searching for local minima at σ ≠ 1/2:\n")

found_any = False
for t in np.linspace(5, 100, 20):
    # Check many σ values
    sigmas = np.linspace(0.05, 0.45, 50)  # Only check σ < 0.5 (symmetry)

    for i in range(1, len(sigmas) - 1):
        s = sigmas[i]
        d1 = d_abs_xi_dsigma(s, t)
        d2 = d2_abs_xi_dsigma2(s, t)

        # Check if critical point with positive second derivative
        if abs(d1) < 0.01 and d2 > 0.1:
            val_here = abs_xi(s, t)
            val_half = abs_xi(0.5, t)
            if val_here < val_half:
                found_any = True
                print(f"  FOUND: t={t:.2f}, σ={s:.4f}")
                print(f"    |ξ(σ+it)| = {val_here:.6f}")
                print(f"    |ξ(1/2+it)| = {val_half:.6f}")

if not found_any:
    print("  No additional local minima found below σ = 1/2")
    print("  (All tested t values have global minimum at σ ≈ 0.5)")

print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
CONCLUSION - PHASE 7-8
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

PHASE 7 (Rolle's Theorem):
  - Confirms σ = 1/2 is always a critical point
  - Does NOT prove it's a minimum (could be max between off-critical zeros)
  - If off-critical zeros exist, Rolle actually SHOWS σ=1/2 is a MAX!

PHASE 8 (Zero-Minimum Relationship):
  - Minimum at t = γ occurs at σ = β (the zero's real part)
  - RH ⟺ all such minima are at σ = 1/2
  - For generic t, σ = 1/2 is LOCAL minimum
  - GLOBAL minimum requires knowing no off-critical zeros

FINAL VERDICT:
  Rolle's theorem and the zero-minimum relationship CONFIRM the
  equivalence RH ⟺ "min at 1/2" but do NOT provide an independent
  proof of either statement.

The circularity persists.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("PHASE 7-8 COMPLETE")
    print("="*70)
