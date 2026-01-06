#!/usr/bin/env python3
"""
Session 03 Phase 4: Large-Scale Zero Spacing Analysis

확장된 영점 분석: 10,000개 영점으로 GUE 일치 검증
더 높은 영점에서의 통계 수렴 확인
"""

import numpy as np
import json
import os
from mpmath import mp, zetazero
from scipy import stats
from scipy.integrate import quad
import matplotlib.pyplot as plt
from datetime import datetime
import time

mp.dps = 25

def wigner_surmise(s):
    """GUE Wigner surmise: P(s) = (32/π²)s² exp(-4s²/π)"""
    return (32 / np.pi**2) * s**2 * np.exp(-4 * s**2 / np.pi)

def compute_zeros_batch(start, end, progress_interval=500):
    """영점 배치 계산"""
    zeros = []
    t_start = time.time()

    for i in range(start, end + 1):
        z = zetazero(i)
        zeros.append({
            'index': i,
            'height': float(z.imag),
            'real_part': float(z.real)
        })

        if i % progress_interval == 0:
            elapsed = time.time() - t_start
            rate = (i - start + 1) / elapsed
            remaining = (end - i) / rate if rate > 0 else 0
            print(f"  Zero #{i}: γ = {zeros[-1]['height']:.4f} "
                  f"({rate:.1f}/s, ~{remaining:.0f}s remaining)")

    return zeros

def compute_normalized_spacings(zeros):
    """정규화 간격 계산"""
    spacings = []
    for i in range(len(zeros) - 1):
        gamma = zeros[i]['height']
        delta = zeros[i+1]['height'] - gamma

        # 정규화: δ̃ = δ × log(γ/(2π)) / (2π)
        log_term = np.log(gamma / (2 * np.pi))
        normalized = delta * log_term / (2 * np.pi)

        spacings.append(normalized)

    return np.array(spacings)

def analyze_by_height_region(zeros, spacings, n_regions=5):
    """높이 구간별 GUE 일치 분석"""
    heights = np.array([z['height'] for z in zeros[:-1]])

    # 구간 분할
    percentiles = np.linspace(0, 100, n_regions + 1)
    boundaries = np.percentile(heights, percentiles)

    results = []
    for i in range(n_regions):
        mask = (heights >= boundaries[i]) & (heights < boundaries[i+1])
        region_spacings = spacings[mask]

        if len(region_spacings) < 50:
            continue

        # 통계
        mean = np.mean(region_spacings)
        std = np.std(region_spacings)

        # KS 검정 (샘플링)
        sample_size = min(500, len(region_spacings))
        sample = np.random.choice(region_spacings, sample_size, replace=False)

        # 연속 상관
        if len(region_spacings) > 1:
            corr, _ = stats.pearsonr(region_spacings[:-1], region_spacings[1:])
        else:
            corr = np.nan

        results.append({
            'region': i + 1,
            'height_range': [float(boundaries[i]), float(boundaries[i+1])],
            'count': int(np.sum(mask)),
            'mean': float(mean),
            'std': float(std),
            'consecutive_correlation': float(corr)
        })

    return results

def compute_higher_correlations(spacings):
    """고차 상관 분석"""
    correlations = {}

    # Lag-1 to Lag-5 상관
    for lag in range(1, 6):
        if len(spacings) > lag:
            corr, p = stats.pearsonr(spacings[:-lag], spacings[lag:])
            correlations[f'lag_{lag}'] = {
                'correlation': float(corr),
                'p_value': float(p)
            }

    return correlations

def compute_number_variance(spacings, L_values=None):
    """
    Number variance Σ²(L) 계산

    이론적으로 GUE의 경우:
    Σ²(L) ~ (2/π²)log(L) + O(1) for large L
    """
    if L_values is None:
        L_values = [0.5, 1, 2, 3, 5, 10, 20]

    results = []
    cumsum = np.cumsum(spacings)

    for L in L_values:
        # 각 위치에서 길이 L 구간의 영점 수
        counts = []
        for i in range(len(cumsum) - 1):
            # 구간 [cumsum[i], cumsum[i] + L]의 영점 수
            end_idx = np.searchsorted(cumsum, cumsum[i] + L)
            n_zeros = end_idx - i
            counts.append(n_zeros)

        if len(counts) > 0:
            variance = np.var(counts)
            # GUE 이론값 (근사)
            gue_prediction = (2 / np.pi**2) * np.log(2 * np.pi * L) + 0.442 if L > 0 else 0

            results.append({
                'L': float(L),
                'variance': float(variance),
                'gue_prediction': float(gue_prediction),
                'ratio': float(variance / gue_prediction) if gue_prediction > 0 else np.nan
            })

    return results

def create_phase4_plots(spacings, region_analysis, correlations, number_variance, output_dir):
    """Phase 4 시각화"""
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))

    # 1. 구간별 평균
    ax1 = axes[0, 0]
    regions = [r['region'] for r in region_analysis]
    means = [r['mean'] for r in region_analysis]
    stds = [r['std'] for r in region_analysis]
    ax1.errorbar(regions, means, yerr=stds, fmt='o-', capsize=5, color='blue')
    ax1.axhline(y=1.0, color='red', linestyle='--', label='Expected = 1.0')
    ax1.set_xlabel('Height Region', fontsize=12)
    ax1.set_ylabel('Mean Normalized Spacing', fontsize=12)
    ax1.set_title('Mean Spacing by Height Region', fontsize=14)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. 구간별 연속 상관
    ax2 = axes[0, 1]
    corrs = [r['consecutive_correlation'] for r in region_analysis]
    ax2.bar(regions, corrs, color='coral', edgecolor='black')
    ax2.axhline(y=-0.27, color='green', linestyle='--', label='GUE prediction ≈ -0.27')
    ax2.set_xlabel('Height Region', fontsize=12)
    ax2.set_ylabel('Consecutive Correlation', fontsize=12)
    ax2.set_title('Correlation by Height Region', fontsize=14)
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # 3. Lag 상관
    ax3 = axes[1, 0]
    lags = list(range(1, 6))
    lag_corrs = [correlations[f'lag_{l}']['correlation'] for l in lags]
    ax3.bar(lags, lag_corrs, color='mediumpurple', edgecolor='black')
    ax3.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax3.set_xlabel('Lag', fontsize=12)
    ax3.set_ylabel('Correlation', fontsize=12)
    ax3.set_title('Lag Correlations', fontsize=14)
    ax3.grid(True, alpha=0.3)

    # 4. Number Variance
    ax4 = axes[1, 1]
    L_vals = [nv['L'] for nv in number_variance]
    variances = [nv['variance'] for nv in number_variance]
    gue_pred = [nv['gue_prediction'] for nv in number_variance]

    ax4.plot(L_vals, variances, 'bo-', label='Observed', markersize=8)
    ax4.plot(L_vals, gue_pred, 'r--', label='GUE prediction', linewidth=2)
    ax4.set_xlabel('L (interval length)', fontsize=12)
    ax4.set_ylabel('Σ²(L)', fontsize=12)
    ax4.set_title('Number Variance', fontsize=14)
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'phase4_analysis.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Phase 4 plot saved to {output_dir}/phase4_analysis.png")

def main():
    """Phase 4 메인 실행"""
    print("=" * 70)
    print("Session 03 - Phase 4: Large-Scale GUE Analysis")
    print("=" * 70)

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESULTS_DIR = os.path.join(BASE_DIR, 'results')
    FIGURES_DIR = os.path.join(BASE_DIR, 'figures')

    # 기존 데이터 확인
    existing_file = os.path.join(RESULTS_DIR, 'all_normalized_spacings.json')

    # 설정
    TARGET_ZEROS = 10000  # 목표 영점 수
    EXISTING_ZEROS = 2000  # 기존 계산된 영점 수

    print(f"\n[Configuration]")
    print(f"  Target zeros: {TARGET_ZEROS}")
    print(f"  Existing zeros: {EXISTING_ZEROS}")
    print(f"  New zeros to compute: {TARGET_ZEROS - EXISTING_ZEROS}")

    # 1. 추가 영점 계산
    print(f"\n[Step 1] Computing additional zeros ({EXISTING_ZEROS+1} to {TARGET_ZEROS})...")
    t_start = time.time()

    new_zeros = compute_zeros_batch(EXISTING_ZEROS + 1, TARGET_ZEROS, progress_interval=1000)

    # 기존 영점 로드 (처음 몇 개의 높이만 필요)
    print("\n[Step 2] Loading existing zeros...")
    with open(os.path.join(RESULTS_DIR, 'spacings_data.json'), 'r') as f:
        existing_data = json.load(f)

    # 기존 영점 재구성 (높이 정보)
    existing_spacings = existing_data['spacings']

    # 전체 영점 목록 생성 (높이만)
    print("\n[Step 3] Reconstructing full zero list...")
    all_zeros = []

    # 기존 영점에서 높이 추출
    for i, s in enumerate(existing_spacings):
        if i == 0:
            all_zeros.append({'index': 1, 'height': s['gamma_n'], 'real_part': 0.5})
        all_zeros.append({'index': i + 2, 'height': s['gamma_n'] + s['raw_delta'], 'real_part': 0.5})

    # 새 영점 추가
    all_zeros.extend(new_zeros)

    print(f"  Total zeros: {len(all_zeros)}")

    # 4. 정규화 간격 계산
    print("\n[Step 4] Computing normalized spacings...")
    all_spacings = compute_normalized_spacings(all_zeros)
    print(f"  Total spacings: {len(all_spacings)}")

    # 5. 전체 통계
    print("\n[Step 5] Computing overall statistics...")
    overall_stats = {
        'count': len(all_spacings),
        'mean': float(np.mean(all_spacings)),
        'std': float(np.std(all_spacings)),
        'min': float(np.min(all_spacings)),
        'max': float(np.max(all_spacings)),
        'median': float(np.median(all_spacings))
    }

    print(f"\n  Statistics (n={overall_stats['count']}):")
    print(f"    Mean: {overall_stats['mean']:.6f}")
    print(f"    Std:  {overall_stats['std']:.6f}")
    print(f"    Min:  {overall_stats['min']:.6f}")
    print(f"    Max:  {overall_stats['max']:.6f}")

    # 6. 구간별 분석
    print("\n[Step 6] Analyzing by height region...")
    region_analysis = analyze_by_height_region(all_zeros, all_spacings, n_regions=5)

    for r in region_analysis:
        print(f"  Region {r['region']}: mean={r['mean']:.4f}, "
              f"corr={r['consecutive_correlation']:.4f}")

    # 7. 고차 상관
    print("\n[Step 7] Computing higher-order correlations...")
    correlations = compute_higher_correlations(all_spacings)

    for lag, data in correlations.items():
        print(f"  {lag}: r={data['correlation']:.4f}")

    # 8. Number Variance
    print("\n[Step 8] Computing number variance...")
    number_variance = compute_number_variance(all_spacings)

    # 9. 시각화
    print("\n[Step 9] Creating visualizations...")
    create_phase4_plots(all_spacings, region_analysis, correlations,
                        number_variance, FIGURES_DIR)

    # 10. 결과 저장
    print("\n[Step 10] Saving results...")

    results = {
        'metadata': {
            'computed_at': datetime.now().isoformat(),
            'total_zeros': len(all_zeros),
            'total_spacings': len(all_spacings),
            'computation_time_seconds': time.time() - t_start
        },
        'overall_statistics': overall_stats,
        'region_analysis': region_analysis,
        'correlations': correlations,
        'number_variance': number_variance
    }

    with open(os.path.join(RESULTS_DIR, 'phase4_large_scale.json'), 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\n  Results saved to {RESULTS_DIR}/phase4_large_scale.json")

    elapsed = time.time() - t_start
    print(f"\n[Completed] Total time: {elapsed:.1f}s")

    print("\n" + "=" * 70)
    print("Phase 4 Analysis Complete!")
    print("=" * 70)

    # 검증
    print("\n[Validation]")
    print(f"  Mean ≈ 1: {'PASS' if abs(overall_stats['mean'] - 1.0) < 0.05 else 'FAIL'} ({overall_stats['mean']:.4f})")
    print(f"  Correlation < 0: {'PASS' if correlations['lag_1']['correlation'] < 0 else 'FAIL'}")

    return results

if __name__ == "__main__":
    results = main()
