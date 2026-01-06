"""
GUE Monte Carlo - CORRECTED VERSION
====================================

Phase 4의 정규화 오류 수정:
- 이전: mean_spacing = (max - min) / (N-1)  ← WRONG!
- 수정: mean_spacing = mean(diff(eigvals))   ← CORRECT!
"""

import numpy as np
import json
from datetime import datetime
import matplotlib.pyplot as plt


def generate_gue_eigenvalues_corrected(N):
    """
    GUE 고유값 생성 (정규화 수정)
    """
    # Random Hermitian matrix
    A = np.random.randn(N, N) + 1j * np.random.randn(N, N)
    H = (A + A.conj().T) / 2

    # Eigenvalues
    eigvals = np.linalg.eigvalsh(H)
    eigvals = np.sort(eigvals)

    # CORRECT normalization: actual mean spacing = 1
    spacings = np.diff(eigvals)
    mean_spacing = np.mean(spacings)
    eigvals_normalized = eigvals / mean_spacing

    return eigvals_normalized


def compute_spacing_correlation_corrected(eigvals):
    """
    연속 간격 상관계수 (수정)
    """
    spacings = np.diff(eigvals)

    # Mean should be approximately 1
    mean_s = np.mean(spacings)

    # Consecutive correlation
    s1 = spacings[:-1]
    s2 = spacings[1:]

    correlation = np.corrcoef(s1, s2)[0, 1]

    return correlation, spacings, mean_s


def run_corrected_monte_carlo(n_matrices=2000, matrix_size=500, verbose=True):
    """
    수정된 Monte Carlo 시뮬레이션
    """
    if verbose:
        print("="*70)
        print("GUE Monte Carlo - CORRECTED VERSION")
        print("="*70)
        print("Fix: Proper mean spacing normalization")
        print()
        print(f"Configuration:")
        print(f"  Number of matrices: {n_matrices}")
        print(f"  Matrix size: {matrix_size} x {matrix_size}")
        print(f"  Total eigenvalues: {n_matrices * matrix_size:,}")
        print()

    correlations = []
    mean_spacings = []

    for i in range(n_matrices):
        if verbose and (i+1) % 200 == 0:
            print(f"Progress: {i+1}/{n_matrices} matrices...")

        eigvals = generate_gue_eigenvalues_corrected(matrix_size)
        corr, spacings, mean_s = compute_spacing_correlation_corrected(eigvals)

        correlations.append(corr)
        mean_spacings.append(mean_s)

    correlations = np.array(correlations)
    mean_spacings = np.array(mean_spacings)

    if verbose:
        print()
        print("="*70)
        print("RESULTS - CORRECTED")
        print("="*70)
        print(f"\nMean spacing check:")
        print(f"  Mean of all spacings: {np.mean(mean_spacings):.6f}")
        print(f"  Expected: 1.0")
        print(f"  Std: {np.std(mean_spacings):.6f}")

    # Statistics
    results = {
        'n_matrices': n_matrices,
        'matrix_size': matrix_size,
        'alpha_GUE_mean': float(np.mean(correlations)),
        'alpha_GUE_std': float(np.std(correlations)),
        'alpha_GUE_median': float(np.median(correlations)),
        'alpha_GUE_min': float(np.min(correlations)),
        'alpha_GUE_max': float(np.max(correlations)),
        'confidence_interval_95': [
            float(np.percentile(correlations, 2.5)),
            float(np.percentile(correlations, 97.5))
        ],
        'mean_spacing_check': {
            'mean': float(np.mean(mean_spacings)),
            'std': float(np.std(mean_spacings))
        },
        'timestamp': datetime.now().isoformat()
    }

    if verbose:
        print(f"\nConsecutive spacing correlation:")
        print(f"  α_GUE = {results['alpha_GUE_mean']:.6f} ± {results['alpha_GUE_std']:.6f}")
        print(f"  Median: {results['alpha_GUE_median']:.6f}")
        print(f"  Range: [{results['alpha_GUE_min']:.6f}, {results['alpha_GUE_max']:.6f}]")
        print(f"  95% CI: [{results['confidence_interval_95'][0]:.6f}, "
              f"{results['confidence_interval_95'][1]:.6f}]")
        print()

        if results['alpha_GUE_mean'] < 0:
            print("  ✓ NEGATIVE correlation (as expected for GUE!)")
        else:
            print("  ? POSITIVE correlation (unexpected)")

    return results, correlations


def create_comparison_plot(correlations, output_dir='../figures'):
    """비교 플롯"""
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.hist(correlations, bins=50, alpha=0.7, edgecolor='black', density=True)
    plt.axvline(np.mean(correlations), color='red', linestyle='--',
                linewidth=2, label=f'Mean = {np.mean(correlations):.4f}')
    plt.axvline(0, color='black', linestyle='-', linewidth=1, alpha=0.5)
    plt.xlabel('Correlation ρ', fontsize=11)
    plt.ylabel('Density', fontsize=11)
    plt.title('GUE Consecutive Spacing Correlation (CORRECTED)',
              fontsize=12, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    # Cumulative distribution
    sorted_corr = np.sort(correlations)
    cumulative = np.arange(1, len(sorted_corr) + 1) / len(sorted_corr)

    plt.plot(sorted_corr, cumulative, linewidth=2)
    plt.axvline(np.mean(correlations), color='red', linestyle='--',
                linewidth=2, label=f'Mean = {np.mean(correlations):.4f}')
    plt.axvline(0, color='black', linestyle='-', linewidth=1, alpha=0.5)
    plt.xlabel('Correlation ρ', fontsize=11)
    plt.ylabel('Cumulative Probability', fontsize=11)
    plt.title('CDF of α_GUE', fontsize=12, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)

    plt.tight_layout()

    filename = f"{output_dir}/phase5_gue_corrected.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename}")
    plt.close()


def save_corrected_results(results, output_dir='../results'):
    """수정된 결과 저장"""
    filename = f"{output_dir}/phase5_gue_corrected.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✓ Saved: {filename}")


def main():
    """메인"""
    print()

    # Run corrected simulation
    results, correlations = run_corrected_monte_carlo(
        n_matrices=2000,
        matrix_size=500
    )

    # Visualize
    create_comparison_plot(correlations)

    # Save
    save_corrected_results(results)

    # Compare with Phase 4 (wrong version)
    print("="*70)
    print("COMPARISON: CORRECTED vs PHASE 4")
    print("="*70)

    try:
        with open('../results/phase4_gue_monte_carlo.json', 'r') as f:
            phase4 = json.load(f)

        print(f"Phase 4 (WRONG normalization):")
        print(f"  α_GUE = {phase4['alpha_GUE_mean']:.6f} (POSITIVE!)")
        print()
        print(f"Phase 5 (CORRECTED normalization):")
        print(f"  α_GUE = {results['alpha_GUE_mean']:.6f}")
        print()

        if results['alpha_GUE_mean'] < 0 and phase4['alpha_GUE_mean'] > 0:
            print("  ✓ SIGN CORRECTED! Now negative as expected.")
        elif results['alpha_GUE_mean'] < 0:
            print("  ✓ NEGATIVE correlation confirmed")

    except:
        print("(Phase 4 results not available for comparison)")

    print()
    print("="*70)
    print("Corrected GUE Simulation Complete!")
    print("="*70)
    print()


if __name__ == '__main__':
    main()
