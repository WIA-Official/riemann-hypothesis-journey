"""
GUE Monte Carlo Simulation
===========================

Compute α_GUE = Corr(s_n, s_{n+1}) from random GUE matrices
to establish the theoretical baseline for WIA-Zigzag Conjecture
"""

import numpy as np
from scipy.stats import unitary_group
import json
from datetime import datetime
import matplotlib.pyplot as plt


def generate_gue_eigenvalues(N):
    """
    Generate eigenvalues from Gaussian Unitary Ensemble

    Method: Random Hermitian matrix
    """
    # Generate random complex matrix
    A = np.random.randn(N, N) + 1j * np.random.randn(N, N)

    # Make Hermitian: H = (A + A†) / 2
    H = (A + A.conj().T) / 2

    # Get eigenvalues
    eigvals = np.linalg.eigvalsh(H)

    # Normalize to unit mean spacing
    eigvals = np.sort(eigvals)
    mean_spacing = (eigvals[-1] - eigvals[0]) / (N - 1)
    eigvals = eigvals / mean_spacing

    return eigvals


def compute_spacing_correlation(eigvals):
    """
    Compute correlation between consecutive spacings
    """
    spacings = np.diff(eigvals)

    # Remove mean to get centered spacings
    spacings_centered = spacings - np.mean(spacings)

    # Compute correlation between s_n and s_{n+1}
    s1 = spacings_centered[:-1]
    s2 = spacings_centered[1:]

    correlation = np.corrcoef(s1, s2)[0, 1]

    return correlation, spacings


def run_monte_carlo(n_matrices=1000, matrix_size=500, verbose=True):
    """
    Run Monte Carlo simulation to estimate α_GUE
    """
    if verbose:
        print("="*70)
        print("GUE Monte Carlo Simulation")
        print("="*70)
        print(f"Configuration:")
        print(f"  Number of matrices: {n_matrices}")
        print(f"  Matrix size: {matrix_size} x {matrix_size}")
        print(f"  Total eigenvalues: {n_matrices * matrix_size:,}")
        print()

    correlations = []
    all_spacings = []

    for i in range(n_matrices):
        if verbose and (i+1) % 100 == 0:
            print(f"Progress: {i+1}/{n_matrices} matrices...")

        eigvals = generate_gue_eigenvalues(matrix_size)
        corr, spacings = compute_spacing_correlation(eigvals)

        correlations.append(corr)
        if i < 10:  # Save spacings from first 10 matrices
            all_spacings.extend(spacings[:100])

    correlations = np.array(correlations)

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
        'correlations_sample': [float(c) for c in correlations[:100]],
        'timestamp': datetime.now().isoformat()
    }

    if verbose:
        print()
        print("="*70)
        print("RESULTS")
        print("="*70)
        print(f"α_GUE = {results['alpha_GUE_mean']:.6f} ± {results['alpha_GUE_std']:.6f}")
        print(f"Median: {results['alpha_GUE_median']:.6f}")
        print(f"Range: [{results['alpha_GUE_min']:.6f}, {results['alpha_GUE_max']:.6f}]")
        print(f"95% CI: [{results['confidence_interval_95'][0]:.6f}, "
              f"{results['confidence_interval_95'][1]:.6f}]")
        print()

    return results, correlations, all_spacings


def create_visualizations(correlations, spacings, output_dir='../figures'):
    """Create visualization plots"""
    print("Creating visualizations...")

    # Figure 1: Histogram of correlations
    plt.figure(figsize=(12, 5))

    plt.subplot(1, 2, 1)
    plt.hist(correlations, bins=50, alpha=0.7, edgecolor='black', density=True)
    plt.axvline(np.mean(correlations), color='red', linestyle='--',
                linewidth=2, label=f'Mean = {np.mean(correlations):.4f}')
    plt.xlabel('Correlation ρ', fontsize=11)
    plt.ylabel('Density', fontsize=11)
    plt.title('Distribution of α_GUE from Monte Carlo', fontsize=12, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    plt.hist(spacings, bins=50, alpha=0.7, edgecolor='black', density=True)
    plt.xlabel('Normalized Spacing', fontsize=11)
    plt.ylabel('Density', fontsize=11)
    plt.title('GUE Spacing Distribution (Wigner)', fontsize=12, fontweight='bold')
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    filename = f"{output_dir}/phase4_gue_monte_carlo.png"
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename}")
    plt.close()


def save_results(results, output_dir='../results'):
    """Save results to JSON"""
    filename = f"{output_dir}/phase4_gue_monte_carlo.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"✓ Saved: {filename}")


def main():
    """Main execution"""
    print()

    # Configuration
    N_MATRICES = 1000  # Number of random matrices
    MATRIX_SIZE = 500  # Size of each matrix

    # Run simulation
    results, correlations, spacings = run_monte_carlo(
        n_matrices=N_MATRICES,
        matrix_size=MATRIX_SIZE
    )

    # Visualize
    create_visualizations(correlations, spacings)

    # Save
    save_results(results)

    # Compare with our measurement
    print("="*70)
    print("COMPARISON WITH RIEMANN ZEROS")
    print("="*70)
    print(f"GUE (theoretical):  α_GUE = {results['alpha_GUE_mean']:.4f} ± {results['alpha_GUE_std']:.4f}")
    print(f"Riemann (measured): α_obs = -0.326 to -0.388 (Phase 3)")
    print()

    # Check if our measurement is within GUE confidence interval
    ci_low, ci_high = results['confidence_interval_95']
    our_measurements = [-0.326, -0.338, -0.388]

    print("Consistency Check:")
    for meas in our_measurements:
        in_ci = ci_low <= meas <= ci_high
        status = "✓ CONSISTENT" if in_ci else "✗ INCONSISTENT"
        print(f"  ρ = {meas:.3f}: {status} with GUE CI")

    print()
    print("="*70)
    print("Monte Carlo Complete!")
    print("="*70)


if __name__ == '__main__':
    main()
