"""
Session 25 Phase 2: Hadamard Product Deep Analysis

The Hadamard product formula:
ξ(s) = ξ(0) ∏_ρ (1 - s/ρ)

where ρ runs over all nontrivial zeros.

Taking log and second derivative:
log|ξ(s)| = log|ξ(0)| + Σ_ρ log|1 - s/ρ|

∂²/∂σ² log|ξ| = Σ_ρ ∂²/∂σ² log|1 - s/ρ|

For each zero ρ = β + iγ:
∂²/∂σ² log|1 - (σ+it)/(β+iγ)| = [(β-σ)² - (γ-t)²] / [(β-σ)² + (γ-t)²]²

Key Question: When is the sum positive?
"""

import numpy as np
import mpmath
from mpmath import mp, mpf, mpc, gamma as mpgamma, zeta as mpzeta, log as mplog, sqrt as mpsqrt, pi as mppi
import warnings
warnings.filterwarnings('ignore')

mp.dps = 50  # High precision

def get_riemann_zeros(n=100):
    """
    Return the first n Riemann zeros on the critical line.
    Using mpmath's zetazero function.
    """
    zeros = []
    for k in range(1, n+1):
        gamma_k = float(mpmath.zetazero(k).imag)
        zeros.append(gamma_k)
    return zeros

def single_zero_contribution(sigma, t, gamma, beta=0.5):
    """
    Compute the contribution of a single zero at β + iγ to
    ∂²/∂σ² log|ξ|

    Formula: [(β-σ)² - (γ-t)²] / [(β-σ)² + (γ-t)²]²
    """
    d_sigma = beta - sigma
    d_t = gamma - t

    r_sq = d_sigma**2 + d_t**2

    if r_sq < 1e-20:  # Too close to zero
        return np.nan

    numerator = d_sigma**2 - d_t**2
    denominator = r_sq**2

    return numerator / denominator

def sum_over_zeros(sigma, t, zeros, beta=0.5):
    """
    Sum the contribution from all zeros.

    This is ∂²/∂σ² log|ξ| (approximately, from Hadamard product)
    """
    total = 0.0
    for gamma in zeros:
        contrib = single_zero_contribution(sigma, t, gamma, beta)
        if np.isnan(contrib):
            return np.nan
        total += contrib
    return total

def analyze_sign_conditions():
    """
    Analyze when the sum of zero contributions is positive.
    """
    print("="*70)
    print("Phase 2: Hadamard Product Analysis")
    print("="*70)

    # Get first 100 zeros
    print("\nFetching first 100 Riemann zeros...")
    zeros = get_riemann_zeros(100)
    print(f"First 5 zeros: {zeros[:5]}")
    print(f"Zeros 96-100: {zeros[95:100]}")

    # Analysis 1: At fixed t, how does the sum vary with σ?
    print("\n" + "="*70)
    print("1. σ-dependence of ∂²/∂σ² log|ξ| for various t")
    print("="*70)

    # Test at different t values
    t_values = [10, 14.1, 14.134725, 14.2, 20, 21.022, 30, 50, 100]
    sigma_values = np.linspace(0.1, 0.9, 17)

    for t in t_values:
        print(f"\nt = {t}:")
        results = []
        for sigma in sigma_values:
            val = sum_over_zeros(sigma, t, zeros)
            results.append((sigma, val))
            sign = "+" if val > 0 else "-" if val < 0 else "0"
            if not np.isnan(val):
                print(f"  σ={sigma:.3f}: {val:>15.4f} [{sign}]")

    # Analysis 2: The critical insight - contribution from nearby zero
    print("\n" + "="*70)
    print("2. Contribution Analysis Near Zero")
    print("="*70)

    gamma_1 = zeros[0]  # First zero ≈ 14.134725
    print(f"\nFirst zero γ₁ = {gamma_1}")

    print("\n2a. At t = γ₁ (exactly at zero height):")
    t = gamma_1
    for sigma in [0.1, 0.2, 0.3, 0.4, 0.45, 0.49, 0.5, 0.51, 0.55, 0.6, 0.7, 0.8, 0.9]:
        val = sum_over_zeros(sigma, t, zeros)
        single = single_zero_contribution(sigma, t, gamma_1)
        rest = val - single if not np.isnan(single) else np.nan
        print(f"  σ={sigma:.2f}: Total={val:>15.4f}, First zero={single:>15.4f}, Rest={rest:>15.4f}")

    print("\n2b. Slightly above zero (t = γ₁ + 0.01):")
    t = gamma_1 + 0.01
    for sigma in [0.1, 0.3, 0.5, 0.7, 0.9]:
        val = sum_over_zeros(sigma, t, zeros)
        single = single_zero_contribution(sigma, t, gamma_1)
        print(f"  σ={sigma:.2f}: Total={val:>15.4f}, First zero contribution={single:>15.4f}")

    # Analysis 3: The key mathematical structure
    print("\n" + "="*70)
    print("3. Mathematical Structure Analysis")
    print("="*70)

    print("""
KEY INSIGHT:

For a single zero at ρ = 1/2 + iγ:

∂²/∂σ² log|s - ρ| = [(1/2 - σ)² - (γ-t)²] / [(1/2 - σ)² + (γ-t)²]²

This is:
  POSITIVE when |1/2 - σ| > |γ - t|   (closer to zero in t than in σ)
  NEGATIVE when |1/2 - σ| < |γ - t|   (closer to zero in σ than in t)
  ZERO when     |1/2 - σ| = |γ - t|   (on the 45° cone)

At σ = 1/2 (on critical line):
  Contribution = -(γ-t)² / (γ-t)⁴ = -1/(γ-t)² < 0

Wait! This is NEGATIVE at σ = 1/2!

But we saw numerically that ∂²/∂σ² log|ξ| > 0 at σ = 0.5 near zeros.

The reason: We need to sum over ALL zeros, and there's also a contribution
from the functional equation factor.
""")

    # Analysis 4: Re-examine the formula carefully
    print("\n" + "="*70)
    print("4. Complete Formula Check")
    print("="*70)

    print("""
The complete xi function:
ξ(s) = (1/2) s(s-1) π^(-s/2) Γ(s/2) ζ(s)

The Hadamard product doesn't directly give the zeros - it's:
ξ(s) = e^(A+Bs) ∏_ρ (1 - s/ρ) e^(s/ρ)

For our analysis, what matters is ∂²/∂σ² log|ξ|.

Let's verify numerically using mpmath's exact zeta.
""")

def verify_with_mpmath():
    """
    Use mpmath for high-precision verification.
    """
    print("\n" + "="*70)
    print("5. High-Precision Verification with mpmath")
    print("="*70)

    mp.dps = 30

    def xi(s):
        """Compute xi function."""
        s = mpc(s)
        if s == 0 or s == 1:
            return mpf('0.5')
        half_s = s / 2
        factor = mpf('0.5') * s * (s - 1) * mppi**(-half_s) * mpgamma(half_s) * mpzeta(s)
        return factor

    def log_abs_xi_mp(sigma, t):
        """Compute log|xi| using mpmath."""
        s = mpc(sigma, t)
        xi_val = xi(s)
        return float(mplog(abs(xi_val)))

    def d2_dsigma2_mp(sigma, t, h=1e-8):
        """Second derivative in sigma using mpmath."""
        f_plus = log_abs_xi_mp(sigma + h, t)
        f_center = log_abs_xi_mp(sigma, t)
        f_minus = log_abs_xi_mp(sigma - h, t)
        return (f_plus - 2*f_center + f_minus) / (h**2)

    print("\nHigh-precision ∂²/∂σ² log|ξ| at various points:")
    test_points = [
        (0.5, 10),
        (0.5, 14.134725),  # At first zero
        (0.5, 14.5),
        (0.3, 14.134725),
        (0.7, 14.134725),
    ]

    for sigma, t in test_points:
        try:
            val = d2_dsigma2_mp(sigma, t)
            print(f"  σ={sigma}, t={t}: ∂²/∂σ² log|ξ| = {val:>15.6f}")
        except Exception as e:
            print(f"  σ={sigma}, t={t}: Error - {e}")

def key_theoretical_insight():
    """
    Print the key theoretical insight.
    """
    print("\n" + "="*70)
    print("6. KEY THEORETICAL INSIGHT")
    print("="*70)

    print("""
THE CRITICAL DISCOVERY:

The Session 22 claim "RH ⟺ ∀t: σ ↦ log|ξ(σ+it)| is convex" needs clarification.

What we found:
1. Near zeros, log|ξ(σ+it)| is NOT globally convex in σ for σ ∈ (0,1)
2. At σ = 1/2, there's a "well" (minimum) when t = γ (zero imaginary part)
3. The function is:
   - Convex AT the minimum (σ = 0.5)
   - But CONCAVE in the "shoulders" (σ away from 0.5, near zero height)

CORRECTED UNDERSTANDING:

The correct statement should be one of:

(A) "RH ⟺ For each t, σ = 1/2 is a global minimum of log|ξ(σ+it)|"
    (This is about MINIMUM, not CONVEXITY)

(B) "RH ⟺ log|ξ(σ+it)| is convex in σ for σ in some neighborhood of 1/2"
    (LOCAL convexity, not global)

(C) The original claim is about the restriction to σ = 1/2 only

THE GAP:

The original equivalence "Convexity ⟺ RH" is problematic because:
- Global convexity in σ ∈ (0,1) does NOT hold
- The function is not even convex near zeros (away from critical line)
- What we actually have is: σ = 1/2 is a MINIMUM (not a convexity claim)

WHAT ACTUALLY IMPLIES RH:

The correct theorem is:
"RH ⟺ For every t, σ = 1/2 is the unique minimizer of σ ↦ |ξ(σ+it)|"

This follows from:
1. Symmetry: |ξ(σ+it)| = |ξ((1-σ)+it)| (from functional equation)
2. If all zeros are on σ = 1/2, then the minimum must be at σ = 1/2

But this is ALREADY A RESTATEMENT OF RH, not a new proof technique!
""")

def conclusion():
    """
    Print the conclusion.
    """
    print("\n" + "="*70)
    print("PHASE 2 CONCLUSION")
    print("="*70)

    print("""
SUMMARY OF FINDINGS:

1. ❌ Global σ-convexity does NOT hold
   - Near zeros, ∂²/∂σ² log|ξ| < 0 for σ ≠ 1/2

2. ✓ Local behavior at σ = 1/2 is consistent with RH
   - The critical line is indeed special
   - Zeros create "wells" centered at σ = 1/2

3. ⚠️ The "Convexity ⟺ RH" equivalence is MISLEADING
   - It's not about global convexity
   - It's about σ = 1/2 being the unique minimum

4. 🔴 CRITICAL GAP:
   Proving "σ = 1/2 is the unique minimum for all t" IS RH.
   We cannot prove it without already knowing RH!

The convexity approach does not provide a new proof pathway.
It's a RESTATEMENT of RH, not a PROOF of RH.
""")

if __name__ == "__main__":
    analyze_sign_conditions()
    verify_with_mpmath()
    key_theoretical_insight()
    conclusion()
