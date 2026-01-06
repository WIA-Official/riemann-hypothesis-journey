"""
Session 25 Phase 1: Harmonic Function Analysis

Key Insight: u(σ,t) = log|ξ(σ+it)| is harmonic away from zeros.

Laplacian: ∂²u/∂σ² + ∂²u/∂t² = 0  (away from zeros)

Therefore: ∂²u/∂σ² = -∂²u/∂t²

This means:
- σ-convexity (∂²u/∂σ² > 0) ⟺ t-concavity (∂²u/∂t² < 0)

Goal: Analyze whether global σ-convexity can be proven from harmonic properties.
"""

import numpy as np
from scipy.special import zeta
import warnings
warnings.filterwarnings('ignore')

def xi_function(s):
    """
    Compute the Riemann xi function:
    ξ(s) = (1/2) s(s-1) π^(-s/2) Γ(s/2) ζ(s)

    Using the reflection formula: ξ(s) = ξ(1-s)
    """
    from scipy.special import gamma as gamma_func

    # Handle potential singularities
    if abs(s) < 1e-10 or abs(s - 1) < 1e-10:
        # Use limiting behavior
        return 0.5  # ξ(0) = ξ(1) = 1/2

    try:
        factor1 = 0.5 * s * (s - 1)
        factor2 = np.pi ** (-s / 2)
        factor3 = gamma_func(s / 2)
        factor4 = complex(zeta(s))
        return factor1 * factor2 * factor3 * factor4
    except:
        return np.nan

def log_abs_xi(sigma, t):
    """Compute log|ξ(σ + it)|"""
    s = complex(sigma, t)
    xi_val = xi_function(s)
    if np.isnan(xi_val) or xi_val == 0:
        return np.nan
    return np.log(np.abs(xi_val))

def numerical_second_derivative_sigma(sigma, t, h=1e-5):
    """
    Compute ∂²/∂σ² log|ξ(σ + it)| numerically
    """
    f_plus = log_abs_xi(sigma + h, t)
    f_center = log_abs_xi(sigma, t)
    f_minus = log_abs_xi(sigma - h, t)

    if np.isnan(f_plus) or np.isnan(f_center) or np.isnan(f_minus):
        return np.nan

    return (f_plus - 2*f_center + f_minus) / (h**2)

def numerical_second_derivative_t(sigma, t, h=1e-5):
    """
    Compute ∂²/∂t² log|ξ(σ + it)| numerically
    """
    f_plus = log_abs_xi(sigma, t + h)
    f_center = log_abs_xi(sigma, t)
    f_minus = log_abs_xi(sigma, t - h)

    if np.isnan(f_plus) or np.isnan(f_center) or np.isnan(f_minus):
        return np.nan

    return (f_plus - 2*f_center + f_minus) / (h**2)

def verify_laplacian_zero(sigma, t, h=1e-5):
    """
    Verify that the Laplacian is (approximately) zero,
    confirming u = log|ξ| is harmonic.
    """
    d2_sigma = numerical_second_derivative_sigma(sigma, t, h)
    d2_t = numerical_second_derivative_t(sigma, t, h)

    if np.isnan(d2_sigma) or np.isnan(d2_t):
        return np.nan

    return d2_sigma + d2_t

def analyze_convexity_structure():
    """
    Analyze the convexity structure of log|ξ(σ+it)|
    in different regions.
    """
    print("="*70)
    print("Phase 1: Harmonic Function Analysis")
    print("="*70)

    # Test points away from zeros
    test_points = [
        (0.25, 5.0),
        (0.5, 5.0),
        (0.75, 5.0),
        (0.25, 10.0),
        (0.5, 10.0),
        (0.75, 10.0),
        (0.25, 14.0),  # Near first zero γ₁ ≈ 14.13
        (0.5, 14.0),
        (0.75, 14.0),
        (0.25, 15.0),
        (0.5, 15.0),
        (0.75, 15.0),
    ]

    print("\n1. Verification that u = log|ξ| is harmonic (Laplacian ≈ 0):")
    print("-" * 70)
    print(f"{'σ':>8} {'t':>8} {'∂²u/∂σ²':>15} {'∂²u/∂t²':>15} {'Laplacian':>15}")
    print("-" * 70)

    for sigma, t in test_points:
        d2_sigma = numerical_second_derivative_sigma(sigma, t)
        d2_t = numerical_second_derivative_t(sigma, t)
        laplacian = verify_laplacian_zero(sigma, t)

        print(f"{sigma:>8.2f} {t:>8.2f} {d2_sigma:>15.6f} {d2_t:>15.6f} {laplacian:>15.2e}")

    # Check σ-convexity (∂²u/∂σ² > 0) along horizontal lines
    print("\n2. σ-Convexity Check (∂²u/∂σ² > 0 means convex in σ):")
    print("-" * 70)

    t_values = [5, 10, 14.1, 14.2, 15, 20, 21.0, 25, 30]
    sigma_values = np.linspace(0.1, 0.9, 9)

    for t in t_values:
        print(f"\nt = {t}:")
        convexity_values = []
        for sigma in sigma_values:
            d2_sigma = numerical_second_derivative_sigma(sigma, t)
            convexity_values.append((sigma, d2_sigma))

        all_positive = all(v > 0 for _, v in convexity_values if not np.isnan(v))
        status = "✓ σ-convex" if all_positive else "✗ NOT σ-convex"

        for sigma, val in convexity_values:
            sign = "+" if val > 0 else "-" if val < 0 else "?"
            print(f"  σ={sigma:.2f}: ∂²u/∂σ² = {val:>12.4f} [{sign}]")
        print(f"  Status: {status}")

def analyze_near_zeros():
    """
    Analyze behavior near known zeros.
    First few zeros: 14.134725, 21.022040, 25.010858, 30.424876, 32.935062
    """
    print("\n" + "="*70)
    print("3. Behavior Near Zeros")
    print("="*70)

    zeros = [14.134725, 21.022040, 25.010858, 30.424876, 32.935062]

    for gamma in zeros:
        print(f"\nNear zero at t = {gamma}:")
        print("-" * 50)

        # Check at σ = 0.5 (critical line)
        offsets = [-0.5, -0.2, -0.1, -0.05, 0.05, 0.1, 0.2, 0.5]

        for delta_t in offsets:
            t = gamma + delta_t
            # Check σ-convexity at σ = 0.5
            d2_sigma_at_half = numerical_second_derivative_sigma(0.5, t)
            # Also check slightly off critical line
            d2_sigma_at_quarter = numerical_second_derivative_sigma(0.25, t)
            d2_sigma_at_three_quarter = numerical_second_derivative_sigma(0.75, t)

            print(f"  t = {t:.4f} (δ={delta_t:+.2f}): "
                  f"∂²u/∂σ² at σ=0.25: {d2_sigma_at_quarter:>10.3f}, "
                  f"σ=0.5: {d2_sigma_at_half:>10.3f}, "
                  f"σ=0.75: {d2_sigma_at_three_quarter:>10.3f}")

def theoretical_analysis():
    """
    Print theoretical framework for the harmonic approach.
    """
    print("\n" + "="*70)
    print("4. Theoretical Framework")
    print("="*70)

    analysis = """
Key Mathematical Framework:

1. HARMONIC PROPERTY
   u(σ,t) = log|ξ(σ+it)| is harmonic where ξ ≠ 0

   ∂²u/∂σ² + ∂²u/∂t² = 0

   Therefore: ∂²u/∂σ² = -∂²u/∂t²

2. CONVEXITY-CONCAVITY DUALITY

   σ-convex (∂²u/∂σ² > 0) ⟺ t-concave (∂²u/∂t² < 0)

3. RH EQUIVALENCE (Session 22)

   RH ⟺ ∀t: σ ↦ log|ξ(σ+it)| is convex

4. THE CRITICAL OBSERVATION

   Near a zero ρ = β + iγ:

   log|ξ(s)| ≈ log|s - ρ| + smooth terms
             = (1/2)log[(σ-β)² + (t-γ)²] + smooth

   Second derivative in σ:
   ∂²/∂σ² [(1/2)log[(σ-β)² + (t-γ)²]]
   = [(t-γ)² - (σ-β)²] / [(σ-β)² + (t-γ)²]²

   This is POSITIVE when |t-γ| > |σ-β|
              NEGATIVE when |t-γ| < |σ-β|

5. THE GAP IN THE PROOF ATTEMPT

   Even assuming RH (β = 1/2), the individual contribution from
   a single zero can be NEGATIVE when we're very close to the zero
   (i.e., when |t-γ| < |σ-1/2|).

   The hope was that the SUM over all zeros would always be positive,
   but this requires proving a non-trivial statement about the
   distribution of zeros.

6. WHY HARMONIC APPROACH ALONE IS INSUFFICIENT

   The harmonic equation gives us:
   ∂²u/∂σ² = -∂²u/∂t²

   But this doesn't directly tell us the SIGN of either quantity.
   We would need to establish that ∂²u/∂t² < 0 everywhere,
   which is equivalent to the original convexity question.

   THE APPROACH IS CIRCULAR: We need convexity to prove convexity.
"""
    print(analysis)

if __name__ == "__main__":
    analyze_convexity_structure()
    analyze_near_zeros()
    theoretical_analysis()
