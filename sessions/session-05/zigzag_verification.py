"""
Phase 5: Zigzag Pattern Verification with Corrected Normalization
==================================================================

목표:
1. 정규화 재검증 (mean spacing = 1 정확히)
2. 대규모 영점으로 상관계수 측정
3. GUE 이론값과 비교
4. WIA-Zigzag 추측 확정
"""

import numpy as np
from mpmath import zetazero, mp
import json
from datetime import datetime
import matplotlib.pyplot as plt

mp.dps = 50


def compute_normalized_zeros(n, verbose=True):
    """
    리만 영점 계산 및 올바른 정규화

    핵심: 평균 간격이 정확히 1이 되도록!
    """
    if verbose:
        print("="*70)
        print(f"Computing {n} Riemann Zeros with Corrected Normalization")
        print("="*70)

    zeros = []

    for i in range(1, n+1):
        if verbose and i % 1000 == 0:
            print(f"  Progress: {i}/{n}")

        gamma = float(zetazero(i).imag)
        zeros.append(gamma)

    zeros = np.array(zeros)

    if verbose:
        print(f"✓ Computed {n} zeros")
        print(f"  Range: γ₁ = {zeros[0]:.4f} to γ_{n} = {zeros[-1]:.4f}")

    # Step 1: 이론적 정규화 (Montgomery)
    normalized = zeros * np.log(zeros) / (2 * np.pi)

    if verbose:
        print(f"\nStep 1: Theoretical normalization")
        print(f"  Formula: γ̃ = γ × log(γ) / (2π)")
        print(f"  Range: {normalized[0]:.4f} to {normalized[-1]:.4f}")

    # Step 2: 간격 계산
    spacings = np.diff(normalized)
    mean_spacing = np.mean(spacings)

    if verbose:
        print(f"\nStep 2: Initial spacing statistics")
        print(f"  Mean spacing: {mean_spacing:.6f}")
        print(f"  Std spacing: {np.std(spacings):.6f}")
        print(f"  Min spacing: {np.min(spacings):.6f}")
        print(f"  Max spacing: {np.max(spacings):.6f}")

    # Step 3: CRITICAL - Rescale to exact mean = 1
    normalized_corrected = normalized / mean_spacing
    spacings_corrected = np.diff(normalized_corrected)

    if verbose:
        print(f"\nStep 3: Corrected normalization (mean = 1 exactly)")
        print(f"  Rescale factor: 1 / {mean_spacing:.6f}")
        print(f"  New mean spacing: {np.mean(spacings_corrected):.10f}")
        print(f"  ✓ Should be exactly 1.0")

    return zeros, normalized_corrected, spacings_corrected


def compute_consecutive_correlation(spacings, verbose=True):
    """
    연속 간격의 상관계수 계산

    핵심: Pearson correlation coefficient
    """
    if verbose:
        print("\n" + "="*70)
        print("Computing Consecutive Spacing Correlation")
        print("="*70)

    n = len(spacings)

    if n < 2:
        print("⚠ Insufficient spacings")
        return None

    # s_n and s_{n+1}
    s1 = spacings[:-1]
    s2 = spacings[1:]

    # Statistics
    mean_s1 = np.mean(s1)
    mean_s2 = np.mean(s2)
    std_s1 = np.std(s1, ddof=1)
    std_s2 = np.std(s2, ddof=1)

    if verbose:
        print(f"Sample size: {len(s1)} consecutive pairs")
        print(f"\nSpacing statistics:")
        print(f"  s₁: mean = {mean_s1:.6f}, std = {std_s1:.6f}")
        print(f"  s₂: mean = {mean_s2:.6f}, std = {std_s2:.6f}")

    # Pearson correlation
    correlation = np.corrcoef(s1, s2)[0, 1]

    if verbose:
        print(f"\n✓ Correlation coefficient:")
        print(f"  ρ(s_n, s_{{n+1}}) = {correlation:.6f}")
        print()

        if correlation < 0:
            print("  → NEGATIVE correlation (Zigzag pattern!)")
        elif correlation > 0:
            print("  → POSITIVE correlation")
        else:
            print("  → NO correlation")

    # Additional analysis: Covariance
    cov = np.cov(s1, s2)[0, 1]

    result = {
        'n_pairs': int(len(s1)),
        'correlation': float(correlation),
        'covariance': float(cov),
        's1_mean': float(mean_s1),
        's1_std': float(std_s1),
        's2_mean': float(mean_s2),
        's2_std': float(std_s2),
        'sample_s1': [float(x) for x in s1[:100]],
        'sample_s2': [float(x) for x in s2[:100]]
    }

    return result, correlation


def compare_with_gue(rho_riemann, verbose=True):
    """
    리만 측정값과 GUE 이론값 비교
    """
    if verbose:
        print("="*70)
        print("Comparison with GUE Theory")
        print("="*70)

    # Phase 4 결과에서 GUE 값 로드
    try:
        with open('results/phase4_gue_monte_carlo.json', 'r') as f:
            gue_data = json.load(f)

        alpha_gue = gue_data['alpha_GUE_mean']
        alpha_gue_std = gue_data['alpha_GUE_std']

        if verbose:
            print(f"GUE (Monte Carlo, N=500k eigenvalues):")
            print(f"  α_GUE = {alpha_gue:.6f} ± {alpha_gue_std:.6f}")
            print()
            print(f"Riemann Zeros (N={rho_riemann}):")
            print(f"  ρ_obs = {rho_riemann:.6f}")
            print()

            diff = rho_riemann - alpha_gue
            diff_sigma = abs(diff) / alpha_gue_std

            print(f"Difference:")
            print(f"  Δ = {diff:.6f}")
            print(f"  Δ / σ_GUE = {diff_sigma:.2f}")

            if abs(diff_sigma) < 2:
                print(f"  ✓ CONSISTENT (within 2σ)")
                status = "consistent"
            elif abs(diff_sigma) < 3:
                print(f"  ⚠ Borderline (2-3σ)")
                status = "borderline"
            else:
                print(f"  ✗ INCONSISTENT (>3σ)")
                status = "inconsistent"

        comparison = {
            'alpha_gue': alpha_gue,
            'alpha_gue_std': alpha_gue_std,
            'rho_riemann': float(rho_riemann),
            'difference': float(diff),
            'sigma_difference': float(diff_sigma),
            'status': status
        }

        return comparison

    except FileNotFoundError:
        print("⚠ Phase 4 GUE data not found")
        return None


def create_visualization(spacings, correlation, output_dir='figures'):
    """시각화"""
    print("\nCreating Phase 5 visualizations...")

    s1 = spacings[:-1]
    s2 = spacings[1:]

    fig = plt.figure(figsize=(16, 10))

    # 1. Scatter plot of consecutive spacings
    plt.subplot(2, 3, 1)
    plt.scatter(s1, s2, s=10, alpha=0.5, edgecolors='none')
    plt.axhline(y=1, color='red', linestyle='--', alpha=0.3, label='Mean')
    plt.axvline(x=1, color='red', linestyle='--', alpha=0.3)
    plt.xlabel('s_n', fontsize=11)
    plt.ylabel('s_{n+1}', fontsize=11)
    plt.title(f'Consecutive Spacings (ρ = {correlation:.4f})',
              fontsize=12, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # 2. Histogram of s1
    plt.subplot(2, 3, 2)
    plt.hist(s1, bins=50, alpha=0.7, edgecolor='black', density=True)
    plt.axvline(x=1, color='red', linestyle='--', linewidth=2, label='Mean = 1')
    plt.xlabel('Spacing s_n', fontsize=11)
    plt.ylabel('Density', fontsize=11)
    plt.title('Spacing Distribution', fontsize=12, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # 3. Correlation by position
    plt.subplot(2, 3, 3)
    window = 100
    rolling_corr = []
    positions = []

    for i in range(0, len(s1) - window, window // 2):
        chunk_s1 = s1[i:i+window]
        chunk_s2 = s2[i:i+window]
        if len(chunk_s1) >= 10:
            r = np.corrcoef(chunk_s1, chunk_s2)[0, 1]
            rolling_corr.append(r)
            positions.append(i + window // 2)

    plt.plot(positions, rolling_corr, 'o-', markersize=4)
    plt.axhline(y=correlation, color='red', linestyle='--',
                linewidth=2, label=f'Overall ρ = {correlation:.4f}')
    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    plt.xlabel('Position (zero index)', fontsize=11)
    plt.ylabel('Local Correlation', fontsize=11)
    plt.title('Correlation Stability', fontsize=12, fontweight='bold')
    plt.legend()
    plt.grid(True, alpha=0.3)

    # 4. Spacing time series (first 500)
    plt.subplot(2, 3, 4)
    n_show = min(500, len(spacings))
    plt.plot(spacings[:n_show], linewidth=0.5, alpha=0.7)
    plt.axhline(y=1, color='red', linestyle='--', linewidth=1, alpha=0.5)
    plt.xlabel('Position', fontsize=11)
    plt.ylabel('Spacing', fontsize=11)
    plt.title('Spacing Time Series (First 500)', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)

    # 5. Autocorrelation function
    plt.subplot(2, 3, 5)
    max_lag = 20
    autocorr = [1.0]  # lag 0

    for lag in range(1, max_lag + 1):
        s_lag1 = spacings[:-lag] if lag > 0 else spacings
        s_lag2 = spacings[lag:]
        r = np.corrcoef(s_lag1, s_lag2)[0, 1]
        autocorr.append(r)

    plt.bar(range(max_lag + 1), autocorr, alpha=0.7, edgecolor='black')
    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    plt.xlabel('Lag', fontsize=11)
    plt.ylabel('Autocorrelation', fontsize=11)
    plt.title('Autocorrelation Function', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)

    # 6. Q-Q plot
    from scipy import stats
    plt.subplot(2, 3, 6)

    # Normalize spacings
    spacings_normalized = (spacings - np.mean(spacings)) / np.std(spacings)
    stats.probplot(spacings_normalized, dist="norm", plot=plt)
    plt.title('Q-Q Plot (Normality Check)', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)

    plt.tight_layout()

    filename = f"{output_dir}/phase5_zigzag_verification.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename}")
    plt.close()


def save_results(zeros, normalized, spacings, correlation_result,
                comparison, output_dir='results'):
    """결과 저장"""
    print("\nSaving Phase 5 results...")

    results = {
        'metadata': {
            'timestamp': datetime.now().isoformat(),
            'phase': 'Phase 5 - Zigzag Verification',
            'n_zeros': len(zeros)
        },
        'normalization': {
            'method': 'γ̃ = γ × log(γ) / (2π), then rescaled to mean=1',
            'mean_spacing': float(np.mean(spacings)),
            'std_spacing': float(np.std(spacings)),
            'min_spacing': float(np.min(spacings)),
            'max_spacing': float(np.max(spacings))
        },
        'consecutive_correlation': correlation_result,
        'gue_comparison': comparison if comparison else {},
        'zigzag_status': 'confirmed' if (correlation_result and
                                         correlation_result['correlation'] < 0)
                        else 'rejected'
    }

    filename = f"{output_dir}/phase5_zigzag_verified.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"✓ Saved: {filename}")


def main():
    """Phase 5 메인 실행"""
    print()
    print("="*70)
    print("PHASE 5: ZIGZAG PATTERN VERIFICATION")
    print("="*70)
    print()

    # Configuration
    N_ZEROS = 10000  # 10,000 zeros for high precision

    print(f"Configuration:")
    print(f"  Number of zeros: {N_ZEROS:,}")
    print(f"  Target: Resolve sign discrepancy")
    print()

    # Step 1: Compute zeros with corrected normalization
    zeros, normalized, spacings = compute_normalized_zeros(N_ZEROS)

    # Step 2: Compute consecutive correlation
    correlation_result, rho = compute_consecutive_correlation(spacings)

    # Step 3: Compare with GUE
    comparison = compare_with_gue(rho)

    # Step 4: Visualize
    create_visualization(spacings, rho)

    # Step 5: Save results
    save_results(zeros, normalized, spacings, correlation_result, comparison)

    # Final verdict
    print("\n" + "="*70)
    print("PHASE 5 VERDICT")
    print("="*70)

    if rho < 0:
        print(f"✓ ZIGZAG PATTERN CONFIRMED")
        print(f"  Correlation: ρ = {rho:.6f} (NEGATIVE)")
    else:
        print(f"✗ ZIGZAG PATTERN REJECTED")
        print(f"  Correlation: ρ = {rho:.6f} (POSITIVE)")

    if comparison:
        print(f"\nConsistency with GUE: {comparison['status'].upper()}")
        print(f"  Difference: {comparison['sigma_difference']:.2f}σ")

    print()
    print("="*70)
    print("Phase 5 Complete!")
    print("="*70)
    print()


if __name__ == '__main__':
    main()
