"""
Session 05 - Phase 1: Montgomery Pair Correlation Analysis
============================================================

리만 영점의 쌍 상관(pair correlation)을 계산하고
GUE(Gaussian Unitary Ensemble)와의 일치를 검증합니다.
"""

import numpy as np
from mpmath import zetazero, mp
import matplotlib.pyplot as plt
import json
import os
from datetime import datetime

mp.dps = 50  # 높은 정밀도


def get_normalized_zeros(n, verbose=True):
    """
    정규화된 영점 높이 반환

    정규화: γ̃ = γ × log(γ)/(2π)
    이렇게 하면 평균 간격이 1이 됩니다.
    """
    if verbose:
        print(f"Computing {n} Riemann zeros...")

    zeros = []
    normalized = []

    for i in range(1, n+1):
        if verbose and i % 100 == 0:
            print(f"  Progress: {i}/{n}")

        gamma = float(zetazero(i).imag)
        zeros.append(gamma)

        # 정규화: γ̃ = γ × log(γ)/(2π)
        gamma_tilde = gamma * np.log(gamma) / (2 * np.pi)
        normalized.append(gamma_tilde)

    if verbose:
        print(f"✓ Computed {n} zeros")
        print(f"  Range: γ₁ = {zeros[0]:.4f} to γ_{n} = {zeros[-1]:.4f}")
        print(f"  Normalized range: {normalized[0]:.4f} to {normalized[-1]:.4f}")

    return zeros, normalized


def pair_correlation(zeros, alpha_range=(-5, 5), bins=200, verbose=True):
    """
    쌍 상관 함수 R₂(α) 계산

    R₂(α) = 영점 쌍 (γᵢ, γⱼ)의 간격 분포
    """
    if verbose:
        print(f"\nComputing pair correlation...")
        print(f"  Alpha range: {alpha_range}")
        print(f"  Bins: {bins}")

    n = len(zeros)
    differences = []

    # 모든 쌍의 차이 계산
    for i in range(n):
        if verbose and i % 100 == 0:
            print(f"  Processing zero {i}/{n}")

        for j in range(i+1, n):
            diff = zeros[j] - zeros[i]
            if alpha_range[0] <= diff <= alpha_range[1]:
                differences.append(diff)

    if verbose:
        print(f"✓ Found {len(differences)} pairs in range")

    # 히스토그램 생성
    hist, bin_edges = np.histogram(
        differences,
        bins=bins,
        range=alpha_range,
        density=True
    )

    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    return bin_centers, hist, differences


def montgomery_formula(alpha):
    """
    Montgomery 쌍 상관 추측 (GUE 예측)

    R₂(α) = 1 - (sin(πα)/(πα))²  for |α| ≤ 1
    R₂(α) = 1                     for |α| > 1

    이것이 GUE(Gaussian Unitary Ensemble)와 일치합니다!
    """
    if abs(alpha) < 1e-10:
        return 0  # R₂(0) = 0 (level repulsion!)
    elif abs(alpha) <= 1:
        sinc = np.sin(np.pi * alpha) / (np.pi * alpha)
        return 1 - sinc**2
    else:
        return 1


def gue_sine_kernel(x):
    """
    GUE sine kernel: K(x) = sin(πx)/(πx)
    쌍 상관: R₂(x) = 1 - K(x)²
    """
    if abs(x) < 1e-10:
        return 1.0
    return np.sin(np.pi * x) / (np.pi * x)


def gue_pair_correlation(alpha):
    """GUE 쌍 상관 함수"""
    return 1 - gue_sine_kernel(alpha)**2


def compute_error(alpha_computed, R2_computed, verbose=True):
    """
    GUE 예측값과의 오차 계산
    """
    if verbose:
        print("\nComputing error vs GUE prediction...")

    errors = []
    details = []

    for a, r in zip(alpha_computed, R2_computed):
        expected = gue_pair_correlation(a)
        error = abs(r - expected)
        errors.append(error)

        details.append({
            'alpha': float(a),
            'computed': float(r),
            'expected': float(expected),
            'error': float(error),
            'relative_error': float(error / (expected + 1e-10))
        })

    stats = {
        'mean_error': float(np.mean(errors)),
        'max_error': float(np.max(errors)),
        'std_error': float(np.std(errors)),
        'median_error': float(np.median(errors)),
        'details': details
    }

    if verbose:
        print(f"✓ Error statistics:")
        print(f"  Mean error:   {stats['mean_error']:.6f}")
        print(f"  Median error: {stats['median_error']:.6f}")
        print(f"  Max error:    {stats['max_error']:.6f}")
        print(f"  Std error:    {stats['std_error']:.6f}")

    return stats


def verify_level_repulsion(alpha, R2, threshold=0.1, verbose=True):
    """
    Level Repulsion 검증: R₂(0) ≈ 0

    영점들이 서로 "밀어내는" 현상을 확인합니다.
    """
    if verbose:
        print("\nVerifying level repulsion (R₂(0) ≈ 0)...")

    # α ≈ 0 근처의 값들 찾기
    near_zero = [(a, r) for a, r in zip(alpha, R2) if abs(a) < threshold]

    if near_zero:
        min_alpha, min_R2 = min(near_zero, key=lambda x: abs(x[0]))

        if verbose:
            print(f"✓ Level repulsion check:")
            print(f"  Closest α to 0: {min_alpha:.6f}")
            print(f"  R₂(α) = {min_R2:.6f}")
            print(f"  Expected: R₂(0) = 0")

            if min_R2 < 0.05:
                print("  ✓ Strong repulsion confirmed!")
            elif min_R2 < 0.1:
                print("  ✓ Moderate repulsion observed")
            else:
                print("  ⚠ Weak repulsion (may need more data)")

        return {
            'alpha_near_zero': float(min_alpha),
            'R2_near_zero': float(min_R2),
            'repulsion_confirmed': min_R2 < 0.1
        }
    else:
        if verbose:
            print("  ⚠ No data points near α=0")
        return None


def create_visualizations(alpha, R2, output_dir='figures'):
    """
    시각화 생성
    """
    print("\nCreating visualizations...")

    # 이론값 계산
    alpha_theory = np.linspace(-5, 5, 1000)
    R2_theory = [montgomery_formula(a) for a in alpha_theory]

    # 1. Pair Correlation 비교
    plt.figure(figsize=(12, 7))
    plt.plot(alpha_theory, R2_theory, 'r-',
             label='Montgomery/GUE Theory', linewidth=2)
    plt.bar(alpha, R2, width=alpha[1]-alpha[0],
            alpha=0.6, label='Computed from Zeros', color='blue')
    plt.axhline(y=1, color='gray', linestyle='--', alpha=0.5, label='R₂=1 (Poisson)')
    plt.axvline(x=0, color='black', linestyle='-', alpha=0.3)
    plt.xlabel('α (normalized spacing)', fontsize=12)
    plt.ylabel('R₂(α)', fontsize=12)
    plt.title('Pair Correlation: Riemann Zeros vs GUE Prediction', fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xlim(-5, 5)
    plt.ylim(-0.1, 1.2)

    filename1 = os.path.join(output_dir, 'pair_correlation.png')
    plt.savefig(filename1, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename1}")
    plt.close()

    # 2. Level Repulsion 확대
    plt.figure(figsize=(10, 6))

    # α ∈ [-2, 2] 구간만
    mask = (alpha >= -2) & (alpha <= 2)
    alpha_zoom = alpha[mask]
    R2_zoom = R2[mask]

    alpha_theory_zoom = np.linspace(-2, 2, 500)
    R2_theory_zoom = [montgomery_formula(a) for a in alpha_theory_zoom]

    plt.plot(alpha_theory_zoom, R2_theory_zoom, 'r-',
             label='Montgomery/GUE', linewidth=2)
    plt.bar(alpha_zoom, R2_zoom, width=alpha_zoom[1]-alpha_zoom[0],
            alpha=0.6, label='Computed', color='blue')
    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    plt.axvline(x=0, color='black', linestyle='-', linewidth=0.8)

    plt.xlabel('α (normalized spacing)', fontsize=12)
    plt.ylabel('R₂(α)', fontsize=12)
    plt.title('Level Repulsion: R₂(0) ≈ 0', fontsize=14, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xlim(-2, 2)

    filename2 = os.path.join(output_dir, 'level_repulsion.png')
    plt.savefig(filename2, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename2}")
    plt.close()

    # 3. GUE Overlay (오차 강조)
    plt.figure(figsize=(12, 8))

    # 상단: 비교
    plt.subplot(2, 1, 1)
    plt.plot(alpha_theory, R2_theory, 'r-',
             label='GUE Theory', linewidth=2)
    plt.scatter(alpha, R2, s=20, alpha=0.6,
                label='Computed', color='blue')
    plt.xlabel('α', fontsize=11)
    plt.ylabel('R₂(α)', fontsize=11)
    plt.title('Pair Correlation: Data vs Theory', fontsize=12, fontweight='bold')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.xlim(-5, 5)

    # 하단: 오차
    plt.subplot(2, 1, 2)
    R2_theory_at_alpha = [montgomery_formula(a) for a in alpha]
    errors = [abs(r - t) for r, t in zip(R2, R2_theory_at_alpha)]

    plt.bar(alpha, errors, width=alpha[1]-alpha[0],
            alpha=0.7, color='orange', label='Absolute Error')
    plt.axhline(y=0.05, color='red', linestyle='--',
                alpha=0.7, label='5% threshold')
    plt.xlabel('α', fontsize=11)
    plt.ylabel('|R₂(computed) - R₂(theory)|', fontsize=11)
    plt.title('Error: Computed vs GUE Prediction', fontsize=12, fontweight='bold')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.xlim(-5, 5)

    plt.tight_layout()
    filename3 = os.path.join(output_dir, 'gue_overlay.png')
    plt.savefig(filename3, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename3}")
    plt.close()

    print("✓ All visualizations created")


def save_results(zeros, normalized_zeros, alpha, R2, differences,
                error_stats, repulsion_check, output_dir='results'):
    """
    결과를 JSON 파일로 저장
    """
    print("\nSaving results...")

    # 1. Correlation data
    correlation_data = {
        'metadata': {
            'timestamp': datetime.now().isoformat(),
            'n_zeros': len(zeros),
            'n_pairs': len(differences),
            'alpha_range': [float(alpha.min()), float(alpha.max())],
            'bins': len(alpha)
        },
        'zeros': {
            'original': [float(z) for z in zeros[:50]],  # 처음 50개만
            'normalized': [float(z) for z in normalized_zeros[:50]]
        },
        'pair_correlation': {
            'alpha': [float(a) for a in alpha],
            'R2': [float(r) for r in R2]
        },
        'differences_sample': [float(d) for d in differences[:1000]]  # 샘플만
    }

    filename1 = os.path.join(output_dir, 'correlation_data.json')
    with open(filename1, 'w') as f:
        json.dump(correlation_data, f, indent=2)
    print(f"✓ Saved: {filename1}")

    # 2. GUE comparison
    # Convert bool to int for JSON serialization
    level_repulsion_data = None
    if repulsion_check:
        level_repulsion_data = {
            'alpha_near_zero': repulsion_check['alpha_near_zero'],
            'R2_near_zero': repulsion_check['R2_near_zero'],
            'repulsion_confirmed': int(repulsion_check['repulsion_confirmed'])
        }

    gue_comparison = {
        'metadata': {
            'timestamp': datetime.now().isoformat(),
            'method': 'Montgomery-GUE formula'
        },
        'error_statistics': {
            'mean_error': error_stats['mean_error'],
            'median_error': error_stats['median_error'],
            'max_error': error_stats['max_error'],
            'std_error': error_stats['std_error']
        },
        'level_repulsion': level_repulsion_data,
        'error_details': error_stats['details'][:100]  # 처음 100개만
    }

    filename2 = os.path.join(output_dir, 'gue_comparison.json')
    with open(filename2, 'w') as f:
        json.dump(gue_comparison, f, indent=2)
    print(f"✓ Saved: {filename2}")

    print("✓ All results saved")


def main():
    """
    Phase 1 메인 실행
    """
    print("=" * 70)
    print("Session 05 - Phase 1: Montgomery Pair Correlation")
    print("=" * 70)

    # 설정
    N_ZEROS = 2000  # 영점 개수 (시작은 2000개로)
    ALPHA_RANGE = (-5, 5)
    BINS = 200

    # 1. 영점 계산
    print("\n[Step 1] Computing Riemann zeros...")
    zeros, normalized_zeros = get_normalized_zeros(N_ZEROS)

    # 2. 쌍 상관 계산
    print("\n[Step 2] Computing pair correlation...")
    alpha, R2, differences = pair_correlation(
        normalized_zeros,
        alpha_range=ALPHA_RANGE,
        bins=BINS
    )

    # 3. GUE 비교
    print("\n[Step 3] Comparing with GUE prediction...")
    error_stats = compute_error(alpha, R2)

    # 4. Level Repulsion 검증
    print("\n[Step 4] Verifying level repulsion...")
    repulsion_check = verify_level_repulsion(alpha, R2)

    # 5. 시각화
    print("\n[Step 5] Creating visualizations...")
    create_visualizations(alpha, R2, output_dir='figures')

    # 6. 결과 저장
    print("\n[Step 6] Saving results...")
    save_results(
        zeros, normalized_zeros, alpha, R2, differences,
        error_stats, repulsion_check, output_dir='results'
    )

    # 요약
    print("\n" + "=" * 70)
    print("PHASE 1 SUMMARY")
    print("=" * 70)
    print(f"✓ Zeros computed: {N_ZEROS}")
    print(f"✓ Pairs analyzed: {len(differences)}")
    print(f"✓ Mean error vs GUE: {error_stats['mean_error']:.6f}")
    print(f"✓ Max error vs GUE: {error_stats['max_error']:.6f}")

    if repulsion_check and repulsion_check['repulsion_confirmed']:
        print(f"✓ Level repulsion confirmed: R₂(0) ≈ {repulsion_check['R2_near_zero']:.6f}")
    else:
        print("⚠ Level repulsion: insufficient data")

    print("\n" + "=" * 70)
    print("Phase 1 Complete!")
    print("=" * 70)


if __name__ == '__main__':
    main()
