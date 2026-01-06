"""
Proposition 2 Analysis: The Key to RH?
======================================

LeClair's Proposition 2:
For σ > 1/2 and t > 20:
    -Re(ζ'/ζ(σ+it)) ≤ (1/2)log(t/2π)

If this holds → RH is TRUE!

We will:
1. Numerically verify this inequality
2. Analyze when/where it might fail
3. Attempt theoretical bounds
"""

import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Use mpmath for high precision
try:
    import mpmath
    mpmath.mp.dps = 50  # 50 decimal places
    HAS_MPMATH = True
except:
    HAS_MPMATH = False
    print("Warning: mpmath not available, using scipy (lower precision)")

def zeta(s):
    """Riemann zeta function"""
    if HAS_MPMATH:
        return complex(mpmath.zeta(s))
    else:
        # Fallback: simple approximation (not accurate)
        return 1.0

def zeta_derivative(s, h=1e-8):
    """Numerical derivative ζ'(s)"""
    if HAS_MPMATH:
        return complex(mpmath.diff(mpmath.zeta, s))
    else:
        # Numerical differentiation
        return (zeta(s + h) - zeta(s - h)) / (2 * h)

def log_derivative_zeta(s):
    """
    Υ(s) = ζ'(s)/ζ(s)

    This is the logarithmic derivative.
    """
    if HAS_MPMATH:
        z = mpmath.zeta(s)
        if abs(z) < 1e-100:
            return float('inf')
        zp = mpmath.diff(mpmath.zeta, s)
        return complex(zp / z)
    else:
        z = zeta(s)
        if abs(z) < 1e-15:
            return float('inf')
        zp = zeta_derivative(s)
        return zp / z

def proposition2_lhs(sigma, t):
    """Left-hand side: -Re(ζ'/ζ(σ+it))"""
    s = complex(sigma, t)
    upsilon = log_derivative_zeta(s)
    return -upsilon.real

def proposition2_rhs(t):
    """Right-hand side: (1/2)log(t/2π)"""
    if t <= 0:
        return float('-inf')
    return 0.5 * np.log(t / (2 * np.pi))

def verify_proposition2(sigma, t):
    """
    Check if Proposition 2 holds at (σ, t)

    Returns (holds, lhs, rhs, margin)
    """
    lhs = proposition2_lhs(sigma, t)
    rhs = proposition2_rhs(t)
    margin = rhs - lhs  # Should be positive if holds
    holds = lhs <= rhs
    return holds, lhs, rhs, margin

def scan_proposition2(sigma_range, t_range, num_points=50):
    """
    Scan Proposition 2 over a grid of (σ, t) values
    """
    sigmas = np.linspace(sigma_range[0], sigma_range[1], num_points)
    ts = np.linspace(t_range[0], t_range[1], num_points)

    results = {
        'all_hold': True,
        'min_margin': float('inf'),
        'min_margin_point': None,
        'violations': []
    }

    for sigma in sigmas:
        for t in ts:
            holds, lhs, rhs, margin = verify_proposition2(sigma, t)
            if not holds:
                results['all_hold'] = False
                results['violations'].append((sigma, t, lhs, rhs, margin))
            if margin < results['min_margin']:
                results['min_margin'] = margin
                results['min_margin_point'] = (sigma, t)

    return results

def theoretical_bound_attempt():
    """
    Attempt to prove Proposition 2 theoretically.

    Known facts about ζ'/ζ:
    1. ζ'/ζ(s) = -Σ_ρ 1/(s-ρ) + analytic terms
    2. For σ > 1: ζ'/ζ(s) = -Σ_n Λ(n)/n^s (von Mangoldt)
    3. Near critical line: dominated by nearby zeros
    """
    print("""
=== Theoretical Analysis of Proposition 2 ===

Known representations of ζ'/ζ(s):

1. Hadamard product formula:
   ζ'/ζ(s) = log(2π) - 1 - γ/2 - 1/(s-1) + Σ_ρ [1/(s-ρ) + 1/ρ]

2. For σ > 1 (Dirichlet series):
   -ζ'/ζ(s) = Σ_n Λ(n)/n^s

   where Λ(n) = von Mangoldt function

3. Stirling approximation contribution:
   From Γ'/Γ terms in ξ'/ξ

Key Observation:
   Near the critical line (σ close to 1/2):
   -Re(ζ'/ζ) is dominated by contributions from nearby zeros

   If zeros are ON the critical line (RH true):
   → Contributions are controlled
   → Proposition 2 should hold

   If zeros are OFF the critical line:
   → Can have anomalously large contributions
   → Proposition 2 may fail

This suggests: Proposition 2 ⟺ RH
""")

def analyze_near_zeros():
    """
    Analyze -Re(ζ'/ζ) near known Riemann zeros
    """
    print("\n=== Analysis Near Known Zeros ===\n")

    # First few Riemann zeros
    zeros = [14.134725, 21.022040, 25.010858, 30.424876, 32.935062]

    print(f"{'t':>10} | {'σ=0.51':>12} | {'σ=0.6':>12} | {'σ=0.8':>12} | {'RHS':>12}")
    print("-" * 65)

    for t in zeros:
        for sigma in [0.51, 0.6, 0.8]:
            lhs = proposition2_lhs(sigma, t)
            rhs = proposition2_rhs(t)
            status = "✓" if lhs <= rhs else "✗"
            if sigma == 0.51:
                print(f"{t:10.2f} | {lhs:12.4f} | ", end="")
            elif sigma == 0.6:
                print(f"{lhs:12.4f} | ", end="")
            else:
                print(f"{lhs:12.4f} | {rhs:12.4f}")

def key_insight():
    """
    The fundamental insight from LeClair's work
    """
    print("""
=== KEY INSIGHT ===

The chain of reasoning:

1. EULER PRODUCT exists for ζ(s):
   ζ(s) = ∏_p (1 - p^{-s})^{-1}

2. This defines a UNITARY S-matrix:
   S(E) = ∏_p exp(iφ_p(E))
   |S| = 1 always

3. Unitary S ⟹ HERMITIAN Hamiltonian H:
   Quantum mechanics: S = exp(iHt)
   |S| = 1 ⟺ H† = H

4. Hermitian H ⟹ REAL spectrum:
   Spectral theorem: Spec(H) ⊂ ℝ

5. Bethe Ansatz connects spectrum to ζ zeros:
   E_n = γ_n where ζ(1/2 + iγ_n) = 0

6. Therefore: γ_n ∈ ℝ

7. So: ρ_n = 1/2 + iγ_n with γ_n ∈ ℝ
   ⟹ Re(ρ_n) = 1/2

8. ⟹ RIEMANN HYPOTHESIS!

The crucial point:
   EULER PRODUCT → UNITARITY → RH

Without Euler product (e.g., Davenport-Heilbronn):
   NO unitarity → zeros can be off critical line
   This is observed! (zeros at σ ≈ 0.809)

QUESTION: Can we prove this rigorously?
""")

def main():
    print("=" * 70)
    print("PROPOSITION 2 ANALYSIS")
    print("The potential key to proving RH")
    print("=" * 70)

    # Check if mpmath is available
    if HAS_MPMATH:
        print("\n✓ Using mpmath for high-precision computation")
    else:
        print("\n⚠ mpmath not available, results may be less accurate")
        print("  Install with: pip install mpmath")

    # Theoretical analysis
    theoretical_bound_attempt()

    # Numerical verification
    print("\n=== Numerical Verification ===")
    print("\nScanning σ ∈ [0.51, 1.0], t ∈ [20, 100]...")

    results = scan_proposition2((0.51, 1.0), (20, 100), num_points=20)

    print(f"\nResults:")
    print(f"  All points satisfy Proposition 2: {results['all_hold']}")
    print(f"  Minimum margin: {results['min_margin']:.6f}")
    if results['min_margin_point']:
        sigma, t = results['min_margin_point']
        print(f"  At point: σ={sigma:.3f}, t={t:.1f}")

    if results['violations']:
        print(f"\n  ⚠ Found {len(results['violations'])} violations!")
        for v in results['violations'][:5]:
            print(f"    σ={v[0]:.3f}, t={v[1]:.1f}: LHS={v[2]:.4f} > RHS={v[3]:.4f}")

    # Analysis near zeros
    if HAS_MPMATH:
        analyze_near_zeros()

    # Key insight
    key_insight()

    print("\n" + "=" * 70)
    print("CONCLUSION")
    print("=" * 70)
    print("""
The LeClair approach offers a NEW perspective on RH:

TRADITIONAL: Analyze zeros directly
NEW: Prove S-matrix unitarity from Euler product

If we can prove:
  "Euler product structure ⟹ Proposition 2 inequality"

Then we prove RH!

This changes the problem from:
  "Where are the zeros?" (intractable)
to:
  "Does the Euler product ensure unitarity?" (potentially provable)

The Davenport-Heilbronn counter-example shows:
  - Functional equation alone is NOT enough
  - Euler product IS the key structure

Next steps:
1. Rigorously prove S-matrix is unitary given Euler product
2. Prove Bethe Ansatz completeness (all zeros captured)
3. Connect to Proposition 2 analytically
""")

if __name__ == "__main__":
    main()
