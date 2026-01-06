"""
Session 05 - Phase 2: GUE Comparison & Refinement
===================================================

랜덤 행렬 이론 예측값을 더 정밀하게 계산하고
실제 영점 데이터와 상세 비교
"""

import numpy as np
import json
import matplotlib.pyplot as plt
from datetime import datetime


def load_phase1_data():
    """Phase 1 데이터 로드"""
    print("Loading Phase 1 data...")

    with open('results/correlation_data.json', 'r') as f:
        corr_data = json.load(f)

    with open('results/gue_comparison.json', 'r') as f:
        gue_data = json.load(f)

    alpha = np.array(corr_data['pair_correlation']['alpha'])
    R2 = np.array(corr_data['pair_correlation']['R2'])

    print(f"✓ Loaded {len(alpha)} alpha points")
    return alpha, R2, corr_data, gue_data


def gue_sine_kernel(x):
    """GUE sine kernel: K(x) = sin(πx)/(πx)"""
    if abs(x) < 1e-10:
        return 1.0
    return np.sin(np.pi * x) / (np.pi * x)


def gue_pair_correlation(alpha):
    """GUE 쌍 상관 함수: R₂(α) = 1 - K(α)²"""
    return 1 - gue_sine_kernel(alpha)**2


def region_specific_analysis(alpha, R2, regions=None):
    """
    구간별 오차 분석

    Regions:
    - Near-zero: |α| < 0.5  (level repulsion zone)
    - Transition: 0.5 ≤ |α| < 1.5 (Montgomery transition)
    - Far: |α| ≥ 1.5 (Poisson limit)
    """
    if regions is None:
        regions = {
            'near_zero': (0, 0.5),
            'transition': (0.5, 1.5),
            'far': (1.5, 5.0)
        }

    print("\n" + "="*60)
    print("Region-Specific Error Analysis")
    print("="*60)

    results = {}

    for region_name, (alpha_min, alpha_max) in regions.items():
        # 구간 내 데이터 필터링
        mask = (np.abs(alpha) >= alpha_min) & (np.abs(alpha) < alpha_max)
        alpha_region = alpha[mask]
        R2_region = R2[mask]

        if len(alpha_region) == 0:
            continue

        # GUE 예측값
        R2_gue = np.array([gue_pair_correlation(a) for a in alpha_region])

        # 오차 계산
        errors = np.abs(R2_region - R2_gue)
        relative_errors = errors / (R2_gue + 1e-10)

        stats = {
            'n_points': int(len(alpha_region)),
            'mean_error': float(np.mean(errors)),
            'median_error': float(np.median(errors)),
            'max_error': float(np.max(errors)),
            'std_error': float(np.std(errors)),
            'mean_relative_error': float(np.mean(relative_errors)),
            'alpha_range': [float(alpha_min), float(alpha_max)]
        }

        results[region_name] = stats

        print(f"\n{region_name.upper()} ({alpha_min} ≤ |α| < {alpha_max}):")
        print(f"  Points: {stats['n_points']}")
        print(f"  Mean error: {stats['mean_error']:.6f}")
        print(f"  Median error: {stats['median_error']:.6f}")
        print(f"  Relative error: {stats['mean_relative_error']*100:.2f}%")

    return results


def statistical_significance_test(alpha, R2):
    """
    통계적 유의성 검증

    Chi-square test for goodness of fit
    """
    print("\n" + "="*60)
    print("Statistical Significance Test")
    print("="*60)

    # GUE 예측값
    R2_gue = np.array([gue_pair_correlation(a) for a in alpha])

    # Chi-square statistic
    # χ² = Σ (observed - expected)² / expected
    chi_square = np.sum((R2 - R2_gue)**2 / (R2_gue + 1e-10))
    dof = len(alpha) - 1  # degrees of freedom

    # Normalized chi-square
    chi_square_normalized = chi_square / dof

    print(f"Chi-square statistic: {chi_square:.2f}")
    print(f"Degrees of freedom: {dof}")
    print(f"Normalized χ²/dof: {chi_square_normalized:.4f}")
    print(f"Expected for good fit: ~1.0")

    if chi_square_normalized < 2.0:
        print("✓ Reasonable fit to GUE prediction")
    elif chi_square_normalized < 5.0:
        print("⚠ Moderate deviation from GUE")
    else:
        print("✗ Significant deviation from GUE")

    return {
        'chi_square': float(chi_square),
        'dof': int(dof),
        'chi_square_normalized': float(chi_square_normalized)
    }


def gue_convergence_analysis(alpha, R2):
    """
    GUE로의 수렴 분석

    더 많은 영점을 사용하면 GUE에 더 가까워지는지 분석
    """
    print("\n" + "="*60)
    print("GUE Convergence Analysis")
    print("="*60)

    # α = 0 근처에서의 수렴
    near_zero_mask = np.abs(alpha) < 0.2
    alpha_near = alpha[near_zero_mask]
    R2_near = R2[near_zero_mask]

    if len(alpha_near) > 0:
        R2_gue_near = np.array([gue_pair_correlation(a) for a in alpha_near])
        error_near = np.mean(np.abs(R2_near - R2_gue_near))
        print(f"Near-zero region (|α| < 0.2):")
        print(f"  Mean error: {error_near:.6f}")
        print(f"  R₂(0) expected: 0.0")
        print(f"  R₂(0) observed: {R2_near[np.argmin(np.abs(alpha_near))]:.6f}")

    # α ≈ 1 에서의 transition
    transition_mask = (np.abs(alpha) >= 0.8) & (np.abs(alpha) <= 1.2)
    alpha_trans = alpha[transition_mask]
    R2_trans = R2[transition_mask]

    if len(alpha_trans) > 0:
        R2_gue_trans = np.array([gue_pair_correlation(a) for a in alpha_trans])
        error_trans = np.mean(np.abs(R2_trans - R2_gue_trans))
        print(f"\nTransition region (0.8 ≤ |α| ≤ 1.2):")
        print(f"  Mean error: {error_trans:.6f}")

    # α > 2 에서 Poisson limit
    far_mask = np.abs(alpha) > 2.0
    alpha_far = alpha[far_mask]
    R2_far = R2[far_mask]

    if len(alpha_far) > 0:
        # Poisson에서는 R₂ → 1
        error_far = np.mean(np.abs(R2_far - 1.0))
        print(f"\nFar region (|α| > 2):")
        print(f"  Mean deviation from Poisson (R₂=1): {error_far:.6f}")

    return {
        'near_zero_error': float(error_near) if len(alpha_near) > 0 else None,
        'transition_error': float(error_trans) if len(alpha_trans) > 0 else None,
        'far_error': float(error_far) if len(alpha_far) > 0 else None
    }


def create_detailed_visualizations(alpha, R2, region_stats, output_dir='figures'):
    """상세 시각화"""
    print("\n" + "="*60)
    print("Creating Phase 2 Visualizations")
    print("="*60)

    # GUE 이론값
    alpha_theory = np.linspace(-5, 5, 1000)
    R2_theory = [gue_pair_correlation(a) for a in alpha_theory]
    R2_gue = np.array([gue_pair_correlation(a) for a in alpha])

    # Figure 1: Region-colored comparison
    plt.figure(figsize=(14, 8))

    # 상단: 구간별 색상 구분
    plt.subplot(2, 1, 1)

    # 배경 구간 표시
    plt.axvspan(-0.5, 0.5, alpha=0.2, color='red', label='Near-zero')
    plt.axvspan(-1.5, -0.5, alpha=0.2, color='orange')
    plt.axvspan(0.5, 1.5, alpha=0.2, color='orange', label='Transition')
    plt.axvspan(-5, -1.5, alpha=0.2, color='green')
    plt.axvspan(1.5, 5, alpha=0.2, color='green', label='Far (Poisson)')

    plt.plot(alpha_theory, R2_theory, 'b-', linewidth=2, label='GUE Theory', zorder=5)
    plt.scatter(alpha, R2, s=30, alpha=0.6, c='red', edgecolors='black',
                linewidth=0.5, label='Computed', zorder=10)

    plt.xlabel('α (normalized spacing)', fontsize=11)
    plt.ylabel('R₂(α)', fontsize=11)
    plt.title('Pair Correlation by Region', fontsize=13, fontweight='bold')
    plt.legend(fontsize=9, loc='upper right')
    plt.grid(True, alpha=0.3)
    plt.xlim(-5, 5)
    plt.ylim(-0.1, 1.2)

    # 하단: 구간별 오차
    plt.subplot(2, 1, 2)
    errors = np.abs(R2 - R2_gue)

    colors = []
    for a in alpha:
        if abs(a) < 0.5:
            colors.append('red')
        elif abs(a) < 1.5:
            colors.append('orange')
        else:
            colors.append('green')

    plt.scatter(alpha, errors, s=30, alpha=0.6, c=colors, edgecolors='black', linewidth=0.5)
    plt.axhline(y=0.05, color='red', linestyle='--', alpha=0.5, label='5% threshold')
    plt.axhline(y=0.1, color='orange', linestyle='--', alpha=0.5, label='10% threshold')

    plt.xlabel('α', fontsize=11)
    plt.ylabel('Absolute Error', fontsize=11)
    plt.title('Error Distribution by Region', fontsize=13, fontweight='bold')
    plt.legend(fontsize=9)
    plt.grid(True, alpha=0.3)
    plt.xlim(-5, 5)

    plt.tight_layout()
    filename1 = f"{output_dir}/phase2_region_analysis.png"
    plt.savefig(filename1, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename1}")
    plt.close()

    # Figure 2: Error histogram by region
    plt.figure(figsize=(12, 6))

    for i, (region_name, (alpha_min, alpha_max)) in enumerate([
        ('Near-zero', (0, 0.5)),
        ('Transition', (0.5, 1.5)),
        ('Far', (1.5, 5.0))
    ]):
        mask = (np.abs(alpha) >= alpha_min) & (np.abs(alpha) < alpha_max)
        errors_region = errors[mask]

        if len(errors_region) > 0:
            plt.subplot(1, 3, i+1)
            plt.hist(errors_region, bins=30, alpha=0.7, edgecolor='black')
            plt.xlabel('Absolute Error', fontsize=10)
            plt.ylabel('Count', fontsize=10)
            plt.title(f'{region_name}\n{alpha_min} ≤ |α| < {alpha_max}',
                     fontsize=11, fontweight='bold')
            plt.grid(True, alpha=0.3)

    plt.tight_layout()
    filename2 = f"{output_dir}/phase2_error_histograms.png"
    plt.savefig(filename2, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename2}")
    plt.close()

    print("✓ Phase 2 visualizations complete")


def save_phase2_results(region_stats, chi_square_stats, convergence_stats,
                        output_dir='results'):
    """Phase 2 결과 저장"""
    print("\nSaving Phase 2 results...")

    results = {
        'metadata': {
            'timestamp': datetime.now().isoformat(),
            'phase': 'Phase 2 - GUE Comparison'
        },
        'region_analysis': region_stats,
        'statistical_tests': chi_square_stats,
        'convergence_analysis': convergence_stats
    }

    filename = f"{output_dir}/phase2_gue_analysis.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"✓ Saved: {filename}")


def main():
    """Phase 2 메인"""
    print("="*70)
    print("Session 05 - Phase 2: GUE Comparison & Refinement")
    print("="*70)

    # 1. Phase 1 데이터 로드
    alpha, R2, corr_data, gue_data = load_phase1_data()

    # 2. 구간별 분석
    region_stats = region_specific_analysis(alpha, R2)

    # 3. 통계적 유의성 검증
    chi_square_stats = statistical_significance_test(alpha, R2)

    # 4. GUE 수렴 분석
    convergence_stats = gue_convergence_analysis(alpha, R2)

    # 5. 상세 시각화
    create_detailed_visualizations(alpha, R2, region_stats)

    # 6. 결과 저장
    save_phase2_results(region_stats, chi_square_stats, convergence_stats)

    print("\n" + "="*70)
    print("PHASE 2 SUMMARY")
    print("="*70)
    print(f"✓ Region-specific analysis complete")
    print(f"✓ Chi-square test: χ²/dof = {chi_square_stats['chi_square_normalized']:.4f}")
    print(f"✓ Convergence analysis complete")
    print(f"✓ Visualizations saved")
    print("\n" + "="*70)
    print("Phase 2 Complete!")
    print("="*70)


if __name__ == '__main__':
    main()
