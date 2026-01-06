#!/usr/bin/env python3
"""
Remmen's Scattering Amplitude Approach to the Riemann Hypothesis

Based on: "Amplitudes and the Riemann Zeta Function" (Phys. Rev. Lett. 127, 241602, 2021)

Key insight:
- Construct scattering amplitude A(s) with poles at s = μ_n²
- where ζ(1/2 ± iμ_n) = 0 (zeta zeros)
- RH ⟺ all masses m_n² = μ_n² are real and positive
- ⟺ the amplitude comes from a consistent QFT

This script explores this connection numerically.
"""

import numpy as np
from scipy.special import zeta
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from typing import List, Tuple, Optional
import cmath

# Known zeros of the Riemann zeta function (imaginary parts)
# First 30 zeros: ρ_n = 1/2 + i*t_n
KNOWN_ZETA_ZEROS = [
    14.134725141734693790,
    21.022039638771554993,
    25.010857580145688763,
    30.424876125859513210,
    32.935061587739189691,
    37.586178158825671257,
    40.918719012147495187,
    43.327073280914999519,
    48.005150881167159727,
    49.773832477672302181,
    52.970321477714460644,
    56.446247697063394804,
    59.347044002602353079,
    60.831778524609809844,
    65.112544048081606660,
    67.079810529494173714,
    69.546401711173979252,
    72.067157674481907582,
    75.704690699083933168,
    77.144840068874805372,
    79.337375020249367922,
    82.910380854086030183,
    84.735492980517050105,
    87.425274613125229406,
    88.809111207634465423,
    92.491899270558484296,
    94.651344040519886966,
    95.870634228245309629,
    98.831194218193692233,
    101.31785100573139122,
]


def compute_masses_from_zeros(zeros: List[float]) -> List[float]:
    """
    Compute masses from zeta zeros.

    If ζ(1/2 + it) = 0, then μ = t and m² = μ² = t²

    Under RH: all t are real ⟹ all m² > 0 (physical masses)
    """
    return [t**2 for t in zeros]


def scattering_amplitude(s: complex, zeros: List[float],
                         couplings: Optional[List[float]] = None) -> complex:
    """
    Compute the scattering amplitude A(s).

    Tree-level exchange amplitude:
    A(s) = Σ_n g_n² / (s - m_n²)

    where m_n² = t_n² (from zeta zeros)

    Args:
        s: Mandelstam variable (center of mass energy squared)
        zeros: List of zeta zero imaginary parts t_n
        couplings: Optional coupling constants g_n (default: all 1)
    """
    if couplings is None:
        # Universal coupling assumption (simplicity of zeros)
        couplings = [1.0] * len(zeros)

    result = 0.0 + 0.0j
    for t_n, g_n in zip(zeros, couplings):
        m_n_sq = t_n ** 2  # Mass squared from zero
        result += g_n**2 / (s - m_n_sq)

    return result


def check_unitarity_condition(zeros: List[float]) -> dict:
    """
    Check unitarity bounds from Remmen's paper.

    Unitarity bounds translate to positivity of odd moments:
    Σ_n (1/μ_n²)^k > 0 for odd k

    Under RH, all μ_n² = t_n² > 0, so this is automatically satisfied.
    """
    results = {}

    for k in [1, 3, 5, 7]:
        moment = sum(1 / (t**2)**k for t in zeros)
        results[f"moment_{k}"] = moment
        results[f"positive_{k}"] = moment > 0

    return results


def analyze_pole_structure(zeros: List[float]):
    """
    Analyze the pole structure of the amplitude.

    The amplitude has poles at s = m_n² = t_n²

    If RH is true:
    - All poles are on the positive real axis
    - This corresponds to physical particle exchange

    If RH were false (hypothetical zero at 1/2 + ε + it):
    - Some m² could be complex or negative
    - Unphysical!
    """
    print("=" * 70)
    print("POLE STRUCTURE ANALYSIS")
    print("=" * 70)

    print("\nPoles of the amplitude (s = m_n² = t_n²):")
    print("-" * 50)
    print(f"{'n':>3} | {'t_n (zero)':>18} | {'m_n² = t_n²':>18} | Physical?")
    print("-" * 50)

    all_physical = True
    for n, t in enumerate(zeros[:15], 1):
        m_sq = t ** 2
        is_physical = m_sq > 0
        all_physical = all_physical and is_physical
        status = "✓ Yes" if is_physical else "✗ No"
        print(f"{n:>3} | {t:>18.10f} | {m_sq:>18.10f} | {status}")

    print("-" * 50)

    if all_physical:
        print("\n✓ All poles are on positive real axis (physical masses)")
        print("  This is CONSISTENT with RH being true")
    else:
        print("\n✗ Some poles are unphysical")
        print("  This would indicate RH is FALSE")

    return all_physical


def compute_amplitude_along_real_axis(zeros: List[float],
                                       s_range: Tuple[float, float] = (0, 300),
                                       n_points: int = 1000) -> Tuple[np.ndarray, np.ndarray]:
    """
    Compute amplitude along real s axis (avoiding poles).
    """
    s_values = np.linspace(s_range[0], s_range[1], n_points)

    # Avoid exact pole positions
    masses_sq = [t**2 for t in zeros]
    epsilon = 0.1

    amplitudes = []
    for s in s_values:
        # Check if too close to a pole
        near_pole = any(abs(s - m_sq) < epsilon for m_sq in masses_sq)
        if near_pole:
            amplitudes.append(np.nan)
        else:
            A = scattering_amplitude(s, zeros)
            amplitudes.append(A.real)

    return s_values, np.array(amplitudes)


def hypothetical_rh_violation(zeros: List[float],
                               epsilon: float = 0.1) -> dict:
    """
    Explore what would happen if RH were false.

    If a zero existed at ρ = (1/2 + ε) + it (off critical line):
    - The "mass" would be complex
    - m² = μ² where ζ((1/2 + ε) + iμ) = 0
    - This doesn't give a simple real mass

    This function simulates the effect of having a hypothetical
    off-line zero and shows why it would break the QFT interpretation.
    """
    print("\n" + "=" * 70)
    print("HYPOTHETICAL RH VIOLATION ANALYSIS")
    print("=" * 70)

    print(f"\nIf RH were false with a zero at ρ = (1/2 + {epsilon}) + it:")
    print("-" * 50)

    # Under RH: ρ = 1/2 + it ⟹ μ = t (real)
    # If violated: ρ = 1/2 + ε + it ⟹ relationship becomes complex

    # Simplified model: if the zero moves off line, the "effective μ"
    # picks up a complex part

    results = {
        "epsilon": epsilon,
        "effects": []
    }

    print("\nEffect on masses (simplified model):")
    print(f"{'Zero':>20} | {'Standard m²':>15} | {'With RH violation':>20}")
    print("-" * 60)

    for t in zeros[:5]:
        standard_m_sq = t ** 2

        # If zero moves off line, the effective contribution to amplitude
        # would have complex mass (unphysical)
        # Simplified: m² → m² + i*ε*f(t) for some function f
        modified_m_sq = t**2 + 1j * epsilon * t

        print(f"t = {t:>15.6f} | {standard_m_sq:>15.6f} | {modified_m_sq}")
        results["effects"].append({
            "t": t,
            "standard": standard_m_sq,
            "modified": modified_m_sq
        })

    print("-" * 60)
    print("\n⚠ Complex masses are UNPHYSICAL in QFT!")
    print("  → Violates unitarity (probability conservation)")
    print("  → The amplitude doesn't come from a consistent theory")
    print("\nThis is why: RH true ⟺ QFT consistent ⟺ masses real")

    return results


def remmen_mapping_visualization(zeros: List[float]):
    """
    Create visualization of the Remmen mapping.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # 1. Zeta zeros on critical line
    ax1 = axes[0, 0]
    ax1.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
    ax1.axvline(x=0.5, color='red', linestyle='--', alpha=0.5, label='Critical line Re=1/2')
    for t in zeros[:15]:
        ax1.plot(0.5, t, 'bo', markersize=8)
        ax1.plot(0.5, -t, 'bo', markersize=8)  # Complex conjugate
    ax1.set_xlabel('Re(s)')
    ax1.set_ylabel('Im(s)')
    ax1.set_title('Riemann Zeta Zeros (on Critical Line)')
    ax1.set_xlim(-0.5, 1.5)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. Masses (pole positions)
    ax2 = axes[0, 1]
    masses_sq = [t**2 for t in zeros[:15]]
    ax2.scatter(masses_sq, [0]*len(masses_sq), c='red', s=100, marker='x', label='Poles (m² = t²)')
    ax2.axhline(y=0, color='gray', linestyle='-', alpha=0.3)
    ax2.set_xlabel('s (Mandelstam variable)')
    ax2.set_ylabel('')
    ax2.set_title('Amplitude Poles on Real Axis')
    ax2.set_xlim(0, 400)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # 3. Amplitude vs s
    ax3 = axes[1, 0]
    s_vals, A_vals = compute_amplitude_along_real_axis(zeros[:10], (0, 300))
    ax3.plot(s_vals, A_vals, 'b-', linewidth=1)
    for m_sq in masses_sq[:10]:
        ax3.axvline(x=m_sq, color='red', linestyle='--', alpha=0.3)
    ax3.set_xlabel('s')
    ax3.set_ylabel('Re[A(s)]')
    ax3.set_title('Scattering Amplitude (diverges at poles)')
    ax3.set_ylim(-5, 5)
    ax3.grid(True, alpha=0.3)

    # 4. Mapping diagram
    ax4 = axes[1, 1]
    ax4.text(0.5, 0.9, "REMMEN MAPPING", fontsize=14, fontweight='bold',
             ha='center', transform=ax4.transAxes)

    mapping_text = """
    Zeta Function              Scattering Amplitude
    ──────────────             ────────────────────

    Zero at ρ = ½ + it    →    Pole at s = t²

    All zeros on Re=½     ⟺    All poles real (s > 0)

    (Riemann Hypothesis)  ⟺    (Physical masses)

                          ⟺    (Consistent QFT)

    ════════════════════════════════════════════════

    PROOF STRATEGY:

    Show A(s) comes from legitimate QFT
    → masses must be real
    → all poles s = t² > 0
    → all t real
    → all zeros at Re = ½
    → RH PROVEN!
    """

    ax4.text(0.5, 0.5, mapping_text, fontsize=10, ha='center', va='center',
             transform=ax4.transAxes, family='monospace')
    ax4.axis('off')

    plt.tight_layout()
    plt.savefig('remmen_mapping.png', dpi=150, bbox_inches='tight')
    print("\nVisualization saved to 'remmen_mapping.png'")
    plt.close()


def analyze_qft_consistency(zeros: List[float]):
    """
    Analyze QFT consistency conditions.

    For a consistent QFT, we need:
    1. Unitarity (probability conservation)
    2. Locality (causality)
    3. Lorentz invariance

    Remmen's mapping:
    - Unitarity → positivity of certain moments
    - Locality → meromorphicity of amplitude
    - Universal coupling → simplicity of zeros
    """
    print("\n" + "=" * 70)
    print("QFT CONSISTENCY ANALYSIS")
    print("=" * 70)

    print("\n1. UNITARITY CHECK")
    print("-" * 40)
    unitarity = check_unitarity_condition(zeros)
    for k in [1, 3, 5, 7]:
        moment = unitarity[f"moment_{k}"]
        positive = unitarity[f"positive_{k}"]
        status = "✓" if positive else "✗"
        print(f"   Moment k={k}: Σ(1/μ²)^{k} = {moment:.10f} > 0? {status}")

    print("\n2. LOCALITY CHECK (Meromorphicity)")
    print("-" * 40)
    print("   Amplitude A(s) = Σ g²/(s - m²)")
    print("   → Meromorphic with simple poles at s = m²")
    print("   → This corresponds to zeta being meromorphic")
    print("   ✓ Satisfied by construction")

    print("\n3. COUPLING UNIVERSALITY (Simple Zeros)")
    print("-" * 40)
    print("   Universal coupling g_n = const")
    print("   → Corresponds to all zeta zeros being simple")
    print("   → No repeated zeros (proven for many zeros)")
    print("   ✓ Assumed/supported by evidence")

    print("\n4. LORENTZ INVARIANCE")
    print("-" * 40)
    print("   Amplitude depends only on Lorentz invariant s")
    print("   ✓ Satisfied by construction")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print("""
    The amplitude A(s) satisfies necessary QFT conditions.

    THE KEY REMAINING QUESTION:
    ══════════════════════════

    Does this amplitude come from a COMPLETE, CONSISTENT QFT?

    If YES → masses must be real → RH is TRUE
    If NO  → no conclusion about RH

    This is where the hard work lies:
    - Need to prove full consistency (not just necessary conditions)
    - Essentially equivalent to proving RH directly
    - But provides NEW PERSPECTIVE and NEW TOOLS
    """)


def main():
    print("=" * 70)
    print("REMMEN'S SCATTERING AMPLITUDE APPROACH TO RH")
    print("=" * 70)
    print("\nBased on: Phys. Rev. Lett. 127, 241602 (2021)")
    print("Core idea: RH ⟺ Amplitude from consistent QFT")

    zeros = KNOWN_ZETA_ZEROS

    # 1. Compute masses from zeros
    print("\n" + "=" * 70)
    print("ZETA ZEROS → PARTICLE MASSES")
    print("=" * 70)

    masses = compute_masses_from_zeros(zeros)
    print(f"\nFirst 10 zeros and corresponding masses:")
    print("-" * 50)
    print(f"{'n':>3} | {'t_n':>18} | {'m_n² = t_n²':>18}")
    print("-" * 50)
    for n, (t, m_sq) in enumerate(zip(zeros[:10], masses[:10]), 1):
        print(f"{n:>3} | {t:>18.10f} | {m_sq:>18.10f}")

    # 2. Analyze pole structure
    analyze_pole_structure(zeros)

    # 3. QFT consistency analysis
    analyze_qft_consistency(zeros)

    # 4. Hypothetical RH violation
    hypothetical_rh_violation(zeros, epsilon=0.1)

    # 5. Create visualization
    print("\n" + "=" * 70)
    print("CREATING VISUALIZATION")
    print("=" * 70)
    remmen_mapping_visualization(zeros)

    # 6. Final summary
    print("\n" + "=" * 70)
    print("FINAL SUMMARY: REMMEN APPROACH")
    print("=" * 70)
    print("""
    WHAT WE SHOWED:
    ═══════════════
    1. Zeta zeros map to scattering amplitude poles
    2. Under RH, all masses are physical (real, positive)
    3. The amplitude satisfies necessary QFT conditions
    4. RH violation would give unphysical (complex) masses

    WHAT REMAINS TO PROVE RH:
    ═════════════════════════
    Prove the amplitude comes from a complete, consistent QFT

    → This is equivalent to proving:
       "The masses MUST be real because the theory is consistent"

    → Rather than assuming RH and deriving real masses,
       we need: QFT consistency → real masses → RH

    THE PARADIGM SHIFT:
    ═══════════════════
    • Traditional: Prove all zeros have Re = 1/2 directly
    • Remmen: Prove amplitude is from consistent QFT

    The second may be more tractable because:
    - We have powerful QFT tools (unitarity, dispersion relations)
    - Physical intuition guides the analysis
    - Different mathematical machinery available

    BUT: Proving QFT consistency is still very hard!
    """)


if __name__ == "__main__":
    main()
