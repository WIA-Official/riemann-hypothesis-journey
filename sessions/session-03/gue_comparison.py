#!/usr/bin/env python3
"""
Session 03: GUE Comparison (Phase 2)
영점 간격 분포와 GUE (Gaussian Unitary Ensemble) 비교

Montgomery-Odlyzko Law: 리만 영점 간격 분포는 GUE 랜덤 행렬의 고유값 간격 분포와 일치
"""

import numpy as np
import json
import os
from scipy import stats
from scipy.integrate import quad
import matplotlib.pyplot as plt

def wigner_surmise(s):
    """
    GUE Wigner surmise: P(s) = (32/π²)s² exp(-4s²/π)

    이는 GUE 랜덤 행렬의 인접 고유값 간격 분포의 근사식입니다.
    """
    return (32 / np.pi**2) * s**2 * np.exp(-4 * s**2 / np.pi)

def wigner_cdf(s):
    """Wigner surmise의 누적분포함수"""
    # 수치적분으로 CDF 계산
    result, _ = quad(wigner_surmise, 0, s)
    return result

def load_spacings(results_dir):
    """저장된 간격 데이터 로드"""
    with open(os.path.join(results_dir, 'all_normalized_spacings.json'), 'r') as f:
        data = json.load(f)
    return np.array(data['normalized_spacings'])

def compare_with_gue(spacings, output_dir):
    """영점 간격 분포와 GUE 비교"""

    # 히스토그램 생성
    n_bins = 50
    hist, bin_edges = np.histogram(spacings, bins=n_bins, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    bin_width = bin_edges[1] - bin_edges[0]

    # 이론적 GUE 분포
    s_range = np.linspace(0, 4, 200)
    theoretical = wigner_surmise(s_range)

    # 각 bin에서의 이론값
    theoretical_at_bins = wigner_surmise(bin_centers)

    # χ² 검정
    # 빈도수 계산 (실제 카운트)
    n_samples = len(spacings)
    observed_counts, _ = np.histogram(spacings, bins=n_bins)

    # 이론적 기대 빈도 계산 (적분 기반)
    expected_counts = np.zeros(n_bins)
    for i in range(n_bins):
        # 각 bin에서의 기대 확률
        prob, _ = quad(wigner_surmise, bin_edges[i], bin_edges[i+1])
        expected_counts[i] = prob * n_samples

    # 기대값이 5 이상인 bin만 사용 (χ² 검정의 조건)
    valid_mask = expected_counts >= 5

    # 합이 같도록 정규화
    if np.sum(valid_mask) > 1:
        obs_valid = observed_counts[valid_mask]
        exp_valid = expected_counts[valid_mask]
        # 기대값을 관측값 합에 맞게 스케일링
        exp_valid_scaled = exp_valid * (np.sum(obs_valid) / np.sum(exp_valid))
        chi2_stat, p_value = stats.chisquare(obs_valid, exp_valid_scaled)
    else:
        chi2_stat, p_value = np.nan, np.nan

    # Kolmogorov-Smirnov 검정 (더 강력한 검정)
    # 경험적 CDF와 이론적 CDF 비교
    sorted_spacings = np.sort(spacings)
    empirical_cdf = np.arange(1, len(sorted_spacings) + 1) / len(sorted_spacings)

    # 이론적 CDF 계산 (벡터화)
    theoretical_cdf = np.array([wigner_cdf(s) for s in sorted_spacings])

    # KS 통계량
    ks_stat = np.max(np.abs(empirical_cdf - theoretical_cdf))
    # KS p-value 근사 (대표본)
    ks_p_value = stats.kstest(spacings, lambda x: np.array([wigner_cdf(xi) for xi in x])).pvalue

    # 평균 절대 오차
    mae = np.mean(np.abs(hist - theoretical_at_bins))

    # 결과 저장
    results = {
        'chi_square': {
            'statistic': float(chi2_stat),
            'p_value': float(p_value),
            'degrees_of_freedom': int(np.sum(valid_mask) - 1),
            'valid_bins': int(np.sum(valid_mask))
        },
        'kolmogorov_smirnov': {
            'statistic': float(ks_stat),
            'p_value': float(ks_p_value)
        },
        'mean_absolute_error': float(mae),
        'wigner_mean': 0.8862269254527579,  # ∫s*P(s)ds = Γ(3/2)*sqrt(π/4) ≈ 0.886
        'empirical_mean': float(np.mean(spacings)),
        'wigner_variance': 0.214602,  # 이론적 분산
        'empirical_variance': float(np.var(spacings))
    }

    return results, hist, bin_centers, theoretical_at_bins, s_range, theoretical

def create_gue_comparison_plot(spacings, hist, bin_centers, theoretical_at_bins,
                                s_range, theoretical, results, output_path):
    """GUE 비교 시각화"""

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # 1. PDF 비교
    ax1 = axes[0, 0]
    ax1.bar(bin_centers, hist, width=bin_centers[1]-bin_centers[0],
            alpha=0.7, color='steelblue', edgecolor='black', label='Observed (Riemann zeros)')
    ax1.plot(s_range, theoretical, 'r-', linewidth=2.5, label='GUE Wigner surmise')
    ax1.set_xlabel('Normalized Spacing (s)', fontsize=12)
    ax1.set_ylabel('Probability Density', fontsize=12)
    ax1.set_title('Zero Spacing Distribution vs GUE', fontsize=14)
    ax1.legend(fontsize=11)
    ax1.grid(True, alpha=0.3)
    ax1.set_xlim(0, 4)

    # 2. 잔차 분석
    ax2 = axes[0, 1]
    residuals = hist - theoretical_at_bins
    ax2.bar(bin_centers, residuals, width=bin_centers[1]-bin_centers[0],
            alpha=0.7, color='coral', edgecolor='black')
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=1)
    ax2.set_xlabel('Normalized Spacing (s)', fontsize=12)
    ax2.set_ylabel('Residual (Observed - GUE)', fontsize=12)
    ax2.set_title('Residuals from GUE Prediction', fontsize=14)
    ax2.grid(True, alpha=0.3)

    # 3. CDF 비교
    ax3 = axes[1, 0]
    sorted_spacings = np.sort(spacings)
    empirical_cdf = np.arange(1, len(sorted_spacings) + 1) / len(sorted_spacings)

    # 이론적 CDF (샘플링)
    cdf_x = np.linspace(0, 4, 100)
    cdf_y = np.array([wigner_cdf(x) for x in cdf_x])

    ax3.plot(sorted_spacings[::20], empirical_cdf[::20], 'b.', markersize=3,
             alpha=0.5, label='Empirical CDF')
    ax3.plot(cdf_x, cdf_y, 'r-', linewidth=2, label='GUE CDF')
    ax3.set_xlabel('Normalized Spacing (s)', fontsize=12)
    ax3.set_ylabel('Cumulative Probability', fontsize=12)
    ax3.set_title('CDF Comparison', fontsize=14)
    ax3.legend(fontsize=11)
    ax3.grid(True, alpha=0.3)

    # 4. 통계 요약
    ax4 = axes[1, 1]
    ax4.axis('off')

    stats_text = f"""
    GUE Comparison Results
    ══════════════════════════════════════

    χ² Test:
      Statistic: {results['chi_square']['statistic']:.4f}
      p-value: {results['chi_square']['p_value']:.4f}
      Valid bins: {results['chi_square']['valid_bins']}
      Result: {'PASS' if results['chi_square']['p_value'] > 0.05 else 'FAIL'} (α=0.05)

    Kolmogorov-Smirnov Test:
      Statistic: {results['kolmogorov_smirnov']['statistic']:.6f}
      p-value: {results['kolmogorov_smirnov']['p_value']:.4f}
      Result: {'PASS' if results['kolmogorov_smirnov']['p_value'] > 0.05 else 'FAIL'} (α=0.05)

    Mean Comparison:
      GUE theoretical: 0.8862
      Empirical: {results['empirical_mean']:.4f}

    Variance Comparison:
      GUE theoretical: 0.2146
      Empirical: {results['empirical_variance']:.4f}

    Mean Absolute Error: {results['mean_absolute_error']:.6f}
    """

    ax4.text(0.1, 0.9, stats_text, transform=ax4.transAxes, fontsize=12,
             verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"GUE comparison plot saved to {output_path}")

def main():
    """Phase 2 메인 실행"""
    print("=" * 60)
    print("Session 03 - Phase 2: GUE Comparison")
    print("=" * 60)

    # 경로 설정
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESULTS_DIR = os.path.join(BASE_DIR, 'results')
    FIGURES_DIR = os.path.join(BASE_DIR, 'figures')

    # 데이터 로드
    print("\n[Step 1] Loading spacing data...")
    spacings = load_spacings(RESULTS_DIR)
    print(f"  Loaded {len(spacings)} spacings")

    # GUE 비교
    print("\n[Step 2] Comparing with GUE distribution...")
    results, hist, bin_centers, theoretical_at_bins, s_range, theoretical = compare_with_gue(spacings, RESULTS_DIR)

    print("\n" + "-" * 40)
    print("GUE Comparison Results:")
    print("-" * 40)
    print(f"  χ² statistic: {results['chi_square']['statistic']:.4f}")
    print(f"  χ² p-value: {results['chi_square']['p_value']:.4f}")
    print(f"  KS statistic: {results['kolmogorov_smirnov']['statistic']:.6f}")
    print(f"  KS p-value: {results['kolmogorov_smirnov']['p_value']:.4f}")
    print(f"  Mean Absolute Error: {results['mean_absolute_error']:.6f}")

    # 시각화
    print("\n[Step 3] Creating comparison plot...")
    create_gue_comparison_plot(
        spacings, hist, bin_centers, theoretical_at_bins,
        s_range, theoretical, results,
        os.path.join(FIGURES_DIR, 'gue_comparison.png')
    )

    # 결과 저장
    print("\n[Step 4] Saving results...")
    with open(os.path.join(RESULTS_DIR, 'gue_comparison.json'), 'w') as f:
        json.dump(results, f, indent=2)
    print(f"  Results saved to {os.path.join(RESULTS_DIR, 'gue_comparison.json')}")

    print("\n" + "=" * 60)
    print("Phase 2 Complete!")
    print("=" * 60)

    # 검증
    print("\n[Validation]")
    chi2_pass = results['chi_square']['p_value'] > 0.05
    ks_pass = results['kolmogorov_smirnov']['p_value'] > 0.05
    print(f"  χ² test (p > 0.05): {'PASS' if chi2_pass else 'FAIL'}")
    print(f"  KS test (p > 0.05): {'PASS' if ks_pass else 'FAIL'}")

    return results

if __name__ == "__main__":
    results = main()
