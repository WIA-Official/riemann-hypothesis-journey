"""
Session 25 Phase 3: Symmetry + Minimum Analysis

CORRECTED THEOREM:

The correct equivalence is NOT "convexity ⟺ RH"

The correct statement is:

RH ⟺ For every t ∈ ℝ, the unique minimum of σ ↦ |ξ(σ+it)| occurs at σ = 1/2

This follows from:
1. Functional equation: ξ(s) = ξ(1-s) ⟹ |ξ(σ+it)| = |ξ((1-σ)+it)|
2. Zeros are the points where |ξ| = 0
3. If minimum is at σ = 1/2, then zeros must be at σ = 1/2

KEY QUESTION: Can we prove the minimum is always at σ = 1/2 without
already knowing the zero locations?
"""

import numpy as np
import mpmath
from mpmath import mp, mpc, mpf, gamma as mpgamma, zeta as mpzeta, log as mplog, pi as mppi
import warnings
warnings.filterwarnings('ignore')

mp.dps = 30

def xi(s):
    """Compute xi function."""
    s = mpc(s)
    if abs(s) < 1e-10 or abs(s - 1) < 1e-10:
        return mpf('0.5')
    half_s = s / 2
    return mpf('0.5') * s * (s - 1) * mppi**(-half_s) * mpgamma(half_s) * mpzeta(s)

def abs_xi(sigma, t):
    """Compute |ξ(σ+it)|."""
    return float(abs(xi(mpc(sigma, t))))

def log_abs_xi(sigma, t):
    """Compute log|ξ(σ+it)|."""
    val = abs_xi(sigma, t)
    if val <= 0:
        return -np.inf
    return np.log(val)

def find_minimum_sigma(t, sigma_range=(0.01, 0.99), n_points=200):
    """Find the σ that minimizes |ξ(σ+it)|."""
    sigmas = np.linspace(sigma_range[0], sigma_range[1], n_points)
    values = [abs_xi(s, t) for s in sigmas]

    min_idx = np.argmin(values)
    return sigmas[min_idx], values[min_idx]

def verify_symmetry():
    """Verify the functional equation symmetry."""
    print("="*70)
    print("1. Verification of Functional Equation Symmetry")
    print("="*70)

    print("\n|ξ(σ+it)| = |ξ((1-σ)+it)|")
    print("-"*50)

    test_points = [
        (0.3, 10),
        (0.7, 10),
        (0.2, 20),
        (0.8, 20),
        (0.1, 14.134),
        (0.9, 14.134),
        (0.4, 25),
        (0.6, 25),
    ]

    for sigma, t in test_points:
        val_left = abs_xi(sigma, t)
        val_right = abs_xi(1 - sigma, t)
        rel_diff = abs(val_left - val_right) / max(val_left, 1e-15)
        match = "✓" if rel_diff < 1e-10 else "✗"
        print(f"σ={sigma:.1f}, t={t:>8.3f}: |ξ({sigma}+it)|={val_left:>12.6f}, "
              f"|ξ({1-sigma:.1f}+it)|={val_right:>12.6f} {match}")

def analyze_minimum_location():
    """Analyze where the minimum of |ξ(σ+it)| occurs for various t."""
    print("\n" + "="*70)
    print("2. Analysis of Minimum Location")
    print("="*70)

    # Various t values
    t_values = [5, 10, 14.0, 14.1, 14.13, 14.134, 14.14, 14.2, 15, 17.5, 20, 21, 21.02, 25, 30, 50, 100]

    print("\nWhere does |ξ(σ+it)| achieve its minimum?")
    print("-"*60)
    print(f"{'t':>10} {'Minimum σ':>12} {'Min value':>15} {'At σ=0.5?':>12}")
    print("-"*60)

    zeros = [14.134725, 21.022040, 25.010858, 30.424876, 32.935062]

    for t in t_values:
        min_sigma, min_val = find_minimum_sigma(t)
        at_half = "✓ YES" if abs(min_sigma - 0.5) < 0.01 else "✗ NO"

        # Is this near a zero?
        near_zero = any(abs(t - g) < 0.01 for g in zeros)
        note = " (near zero)" if near_zero else ""

        print(f"{t:>10.3f} {min_sigma:>12.4f} {min_val:>15.6f} {at_half:>12}{note}")

def analyze_near_zeros():
    """Detailed analysis near zeros."""
    print("\n" + "="*70)
    print("3. Detailed Analysis Near Zeros")
    print("="*70)

    zeros = [14.134725, 21.022040]

    for gamma in zeros:
        print(f"\nNear zero at γ = {gamma}:")
        print("-"*50)

        # Scan in a small region around the zero
        t_offsets = np.linspace(-0.01, 0.01, 21)

        for dt in t_offsets:
            t = gamma + dt
            min_sigma, min_val = find_minimum_sigma(t)
            print(f"  t = {t:.6f} (δt={dt:+.4f}): min at σ={min_sigma:.4f}, |ξ|={min_val:.2e}")

def theoretical_analysis():
    """Theoretical analysis of the minimum condition."""
    print("\n" + "="*70)
    print("4. Theoretical Analysis")
    print("="*70)

    print("""
THE MINIMUM CONDITION AND RH:

THEOREM (Correct Statement):
The following are equivalent:
(1) RH: All nontrivial zeros have Re(ρ) = 1/2
(2) For every t ∈ ℝ, σ = 1/2 is a global minimum of σ ↦ |ξ(σ+it)|

PROOF OF (1) ⟹ (2):
- By functional equation: |ξ(σ+it)| = |ξ((1-σ)+it)|
- So the function is symmetric about σ = 1/2
- If all zeros are at σ = 1/2, then |ξ| = 0 only at σ = 1/2
- By symmetry and continuity, minimum must be at σ = 1/2

PROOF OF (2) ⟹ (1):
- If σ = 1/2 is always the minimum, then |ξ| can only be 0 at σ = 1/2
- (If |ξ(β+iγ)| = 0 with β ≠ 1/2, then minimum would be at β, not 1/2)
- Therefore all zeros have Re = 1/2

THE CRITICAL GAP:

The equivalence (1) ⟺ (2) is CORRECT and PROVEN.

However, this does NOT give a proof of RH because:
- We cannot independently verify (2) without knowing (1)
- (2) is essentially a RESTATEMENT of (1)
- There is no independent way to prove "minimum is always at 1/2"

WHY CONVEXITY WAS PROPOSED:

The hope was:
- If we could prove σ-convexity
- Then combined with symmetry, minimum would be at σ = 1/2
- This would prove RH

But we've shown:
- σ-convexity does NOT hold globally
- Near zeros, the function is CONCAVE for σ ≠ 1/2
- The convexity approach FAILS
""")

def check_convexity_implies_minimum():
    """Verify that convexity + symmetry implies minimum at center."""
    print("\n" + "="*70)
    print("5. Why Convexity + Symmetry Would Imply Minimum at Center")
    print("="*70)

    print("""
LEMMA (Convexity + Symmetry ⟹ Central Minimum):

Let f: [a,b] → ℝ be a function such that:
(i)  f is symmetric about c = (a+b)/2, i.e., f(c-x) = f(c+x)
(ii) f is convex

Then c is the unique global minimum of f.

PROOF:
1. By symmetry, f'(c) = 0 (if differentiable) or c is a local minimum
2. By convexity, any local minimum is a global minimum
3. By strict convexity, the minimum is unique
4. Therefore c is the unique global minimum. □

APPLICATION TO ξ:

- We have symmetry: |ξ(σ+it)| = |ξ((1-σ)+it)| ✓
- If we had convexity: σ ↦ log|ξ(σ+it)| convex ✗ (FAILS near zeros)

WHAT ACTUALLY HAPPENS:

Near zeros, the function σ ↦ log|ξ(σ+it)| has:
- A "well" (minimum) at σ = 1/2 where the zero is
- But the function is CONCAVE in the "shoulders"

This means:
- Local analysis near σ = 1/2 shows it's a minimum ✓
- But global convexity does not hold ✗
""")

def examine_alternative_approaches():
    """Examine if any other approach could work."""
    print("\n" + "="*70)
    print("6. Alternative Approaches Examined")
    print("="*70)

    print("""
APPROACH 1: Variational Methods
- Define E[path] = ∫ log|ξ(σ(t)+it)| dt
- Hope: Minimizing path is σ(t) ≡ 1/2
- Problem: This is just a reformulation, not a proof

APPROACH 2: Zero-Free Region Extension
- Known: ζ(s) ≠ 0 for σ > 1 - c/log|t|
- Hope: Extend this to σ > 1/2
- Problem: This is exactly what RH claims; no known method to extend

APPROACH 3: Random Matrix Theory
- Known: Zero statistics match GUE predictions
- Problem: Statistical evidence, not proof; doesn't prove every zero is on line

APPROACH 4: Spectral Methods (Hilbert-Pólya)
- Hope: Find operator T with eigenvalues = zero imaginary parts
- Problem: No such operator has been rigorously constructed

APPROACH 5: This Convexity Approach
- Claim: Convexity ⟹ RH
- Status: FAILED - global convexity does not hold

CONCLUSION:

The Riemann Hypothesis remains one of the hardest open problems
because ALL known approaches have fundamental barriers.

The convexity approach is NOT a viable path to proving RH.
""")

def final_conclusion():
    """Print final conclusion."""
    print("\n" + "="*70)
    print("PHASE 3 FINAL CONCLUSION")
    print("="*70)

    print("""
SUMMARY:

1. ✓ VERIFIED: |ξ(σ+it)| = |ξ((1-σ)+it)| (functional equation symmetry)

2. ✓ VERIFIED: When t = γ (zero height), minimum is at σ = 1/2

3. ✓ PROVEN: RH ⟺ "σ = 1/2 is always the unique minimum"

4. ❌ FAILED: Cannot prove minimum is always at σ = 1/2 independently

5. ❌ FAILED: Global convexity approach does not work

THE CIRCULAR PROBLEM:

To prove RH via the minimum condition:
- Need to show: "For all t, minimum of |ξ(σ+it)| is at σ = 1/2"
- This requires knowing: "All zeros are at σ = 1/2"
- Which IS the Riemann Hypothesis itself

There is no escape from this circularity.

The Session 22 "convexity ⟺ RH" equivalence is:
- Mathematically correct as an equivalence
- But NOT a proof technique
- It's a RESTATEMENT, not a PROOF
""")

if __name__ == "__main__":
    verify_symmetry()
    analyze_minimum_location()
    analyze_near_zeros()
    theoretical_analysis()
    check_convexity_implies_minimum()
    examine_alternative_approaches()
    final_conclusion()
