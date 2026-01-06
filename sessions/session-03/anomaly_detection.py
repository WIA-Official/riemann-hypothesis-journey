#!/usr/bin/env python3
"""
Session 03: Pattern Exploration (Phase 3)
이상 간격 탐색 및 패턴 분석

1. 이상 간격 탐색 (극단적으로 작거나 큰 간격)
2. 연속 간격 상관관계 분석 (δₙ vs δₙ₊₁)
3. 높이별 간격 변화 분석
"""

import numpy as np
import json
import os
from scipy import stats
import matplotlib.pyplot as plt

def load_spacings_detailed(results_dir):
    """상세 간격 데이터 로드"""
    with open(os.path.join(results_dir, 'spacings_data.json'), 'r') as f:
        data = json.load(f)
    return data['spacings']

def load_all_spacings(results_dir):
    """모든 정규화 간격 로드"""
    with open(os.path.join(results_dir, 'all_normalized_spacings.json'), 'r') as f:
        data = json.load(f)
    return np.array(data['normalized_spacings'])

def find_anomalous_spacings(spacings, threshold=3.0):
    """
    이상 간격 탐색 (z-score 기반)

    Parameters:
        spacings: 정규화된 간격 배열
        threshold: z-score 임계값 (기본값 3.0)

    Returns:
        anomalies: 이상 간격 목록
    """
    mean = np.mean(spacings)
    std = np.std(spacings)

    anomalies = {
        'small': [],  # 극단적으로 작은 간격
        'large': []   # 극단적으로 큰 간격
    }

    for i, s in enumerate(spacings):
        z_score = (s - mean) / std

        if abs(z_score) > threshold:
            entry = {
                'index': i + 1,  # 1-based index
                'spacing': float(s),
                'z_score': float(z_score)
            }

            if z_score < 0:
                anomalies['small'].append(entry)
            else:
                anomalies['large'].append(entry)

    return anomalies

def analyze_consecutive_correlation(spacings):
    """
    연속 간격 상관관계 분석 (δₙ vs δₙ₊₁)

    GUE 이론에서는 연속 간격 사이에 음의 상관관계가 예측됨
    (큰 간격 다음에는 작은 간격이 올 가능성이 높음)
    """
    delta_n = spacings[:-1]      # δₙ
    delta_n_plus_1 = spacings[1:]  # δₙ₊₁

    # 피어슨 상관계수
    pearson_corr, pearson_p = stats.pearsonr(delta_n, delta_n_plus_1)

    # 스피어만 상관계수 (순위 기반)
    spearman_corr, spearman_p = stats.spearmanr(delta_n, delta_n_plus_1)

    # 회귀 분석
    slope, intercept, r_value, p_value, std_err = stats.linregress(delta_n, delta_n_plus_1)

    return {
        'pearson': {
            'correlation': float(pearson_corr),
            'p_value': float(pearson_p)
        },
        'spearman': {
            'correlation': float(spearman_corr),
            'p_value': float(spearman_p)
        },
        'linear_regression': {
            'slope': float(slope),
            'intercept': float(intercept),
            'r_squared': float(r_value**2),
            'p_value': float(p_value),
            'std_error': float(std_err)
        }
    }

def analyze_height_dependence(detailed_spacings):
    """
    높이별 간격 변화 분석

    영점 높이가 증가함에 따라 정규화된 간격의 통계가 어떻게 변하는지 분석
    """
    heights = np.array([s['gamma_n'] for s in detailed_spacings])
    normalized = np.array([s['normalized_delta'] for s in detailed_spacings])

    # 높이 구간별 분석
    n_bins = 10
    bin_edges = np.linspace(heights.min(), heights.max(), n_bins + 1)

    bin_stats = []
    for i in range(n_bins):
        mask = (heights >= bin_edges[i]) & (heights < bin_edges[i+1])
        if np.sum(mask) > 10:
            bin_spacings = normalized[mask]
            bin_stats.append({
                'height_range': [float(bin_edges[i]), float(bin_edges[i+1])],
                'height_center': float((bin_edges[i] + bin_edges[i+1]) / 2),
                'count': int(np.sum(mask)),
                'mean': float(np.mean(bin_spacings)),
                'std': float(np.std(bin_spacings)),
                'median': float(np.median(bin_spacings))
            })

    # 높이와 간격의 상관관계
    corr, p_value = stats.pearsonr(heights, normalized)

    return {
        'bin_statistics': bin_stats,
        'overall_correlation': {
            'pearson': float(corr),
            'p_value': float(p_value)
        }
    }

def analyze_consecutive_triplets(spacings):
    """
    3연속 간격 패턴 분석

    콜라츠 연결 가설: 연속 쌍이 특정 패턴을 따르는지?
    δₙ + δₙ₊₁ 분포 및 δₙ + δₙ₊₁ + δₙ₊₂ 분포 분석
    """
    # 2연속 합
    pair_sums = spacings[:-1] + spacings[1:]

    # 3연속 합
    triplet_sums = spacings[:-2] + spacings[1:-1] + spacings[2:]

    return {
        'pair_sums': {
            'mean': float(np.mean(pair_sums)),
            'std': float(np.std(pair_sums)),
            'expected_mean': 2.0,  # 평균 간격이 1이면 2연속 합의 기대값은 2
            'min': float(np.min(pair_sums)),
            'max': float(np.max(pair_sums))
        },
        'triplet_sums': {
            'mean': float(np.mean(triplet_sums)),
            'std': float(np.std(triplet_sums)),
            'expected_mean': 3.0,  # 평균 간격이 1이면 3연속 합의 기대값은 3
            'min': float(np.min(triplet_sums)),
            'max': float(np.max(triplet_sums))
        }
    }

def create_pattern_plots(spacings, detailed_spacings, anomalies, consecutive_corr,
                         height_analysis, triplet_analysis, output_dir):
    """패턴 분석 시각화"""

    fig, axes = plt.subplots(2, 3, figsize=(18, 12))

    # 1. 이상 간격 분포
    ax1 = axes[0, 0]
    ax1.hist(spacings, bins=50, density=True, alpha=0.7, color='steelblue', edgecolor='black')
    mean = np.mean(spacings)
    std = np.std(spacings)

    # 이상 간격 표시
    small_spacings = [a['spacing'] for a in anomalies['small']]
    large_spacings = [a['spacing'] for a in anomalies['large']]

    if small_spacings:
        ax1.axvline(x=mean - 3*std, color='red', linestyle='--', linewidth=2, label=f'3σ threshold')
        for s in small_spacings[:5]:  # 처음 5개만 표시
            ax1.axvline(x=s, color='orange', alpha=0.5, linewidth=1)

    if large_spacings:
        ax1.axvline(x=mean + 3*std, color='red', linestyle='--', linewidth=2)
        for s in large_spacings[:5]:
            ax1.axvline(x=s, color='purple', alpha=0.5, linewidth=1)

    ax1.set_xlabel('Normalized Spacing', fontsize=11)
    ax1.set_ylabel('Density', fontsize=11)
    ax1.set_title(f'Anomalous Spacings (|z| > 3)\nSmall: {len(anomalies["small"])}, Large: {len(anomalies["large"])}', fontsize=12)
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # 2. 연속 간격 산점도 (δₙ vs δₙ₊₁)
    ax2 = axes[0, 1]
    delta_n = spacings[:-1]
    delta_n_plus_1 = spacings[1:]
    ax2.scatter(delta_n, delta_n_plus_1, alpha=0.3, s=5, color='blue')

    # 회귀선
    slope = consecutive_corr['linear_regression']['slope']
    intercept = consecutive_corr['linear_regression']['intercept']
    x_line = np.linspace(0, 3, 100)
    ax2.plot(x_line, slope * x_line + intercept, 'r-', linewidth=2,
             label=f'y = {slope:.3f}x + {intercept:.3f}')

    ax2.set_xlabel('δₙ (Current Spacing)', fontsize=11)
    ax2.set_ylabel('δₙ₊₁ (Next Spacing)', fontsize=11)
    ax2.set_title(f'Consecutive Spacing Correlation\nr = {consecutive_corr["pearson"]["correlation"]:.4f}', fontsize=12)
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.set_xlim(0, 3)
    ax2.set_ylim(0, 3)

    # 3. 높이별 평균 간격
    ax3 = axes[0, 2]
    bin_stats = height_analysis['bin_statistics']
    heights = [b['height_center'] for b in bin_stats]
    means = [b['mean'] for b in bin_stats]
    stds = [b['std'] for b in bin_stats]

    ax3.errorbar(heights, means, yerr=stds, fmt='o-', capsize=5, color='green')
    ax3.axhline(y=1.0, color='red', linestyle='--', label='Expected mean = 1')
    ax3.set_xlabel('Zero Height (γ)', fontsize=11)
    ax3.set_ylabel('Mean Normalized Spacing', fontsize=11)
    ax3.set_title('Spacing Statistics by Height', fontsize=12)
    ax3.legend()
    ax3.grid(True, alpha=0.3)

    # 4. 2연속 합 분포
    ax4 = axes[1, 0]
    pair_sums = spacings[:-1] + spacings[1:]
    ax4.hist(pair_sums, bins=50, density=True, alpha=0.7, color='coral', edgecolor='black')
    ax4.axvline(x=2.0, color='red', linestyle='--', linewidth=2, label='Expected = 2.0')
    ax4.axvline(x=np.mean(pair_sums), color='green', linestyle='-', linewidth=2,
                label=f'Observed = {np.mean(pair_sums):.4f}')
    ax4.set_xlabel('δₙ + δₙ₊₁', fontsize=11)
    ax4.set_ylabel('Density', fontsize=11)
    ax4.set_title('Consecutive Pair Sum Distribution', fontsize=12)
    ax4.legend()
    ax4.grid(True, alpha=0.3)

    # 5. 3연속 합 분포
    ax5 = axes[1, 1]
    triplet_sums = spacings[:-2] + spacings[1:-1] + spacings[2:]
    ax5.hist(triplet_sums, bins=50, density=True, alpha=0.7, color='mediumpurple', edgecolor='black')
    ax5.axvline(x=3.0, color='red', linestyle='--', linewidth=2, label='Expected = 3.0')
    ax5.axvline(x=np.mean(triplet_sums), color='green', linestyle='-', linewidth=2,
                label=f'Observed = {np.mean(triplet_sums):.4f}')
    ax5.set_xlabel('δₙ + δₙ₊₁ + δₙ₊₂', fontsize=11)
    ax5.set_ylabel('Density', fontsize=11)
    ax5.set_title('Consecutive Triplet Sum Distribution', fontsize=12)
    ax5.legend()
    ax5.grid(True, alpha=0.3)

    # 6. 간격 시계열
    ax6 = axes[1, 2]
    ax6.plot(spacings, alpha=0.5, linewidth=0.5)
    ax6.axhline(y=1.0, color='red', linestyle='--', linewidth=1, label='Mean = 1')

    # 이동평균
    window = 50
    moving_avg = np.convolve(spacings, np.ones(window)/window, mode='valid')
    x_range = np.arange(len(moving_avg)) + window//2
    ax6.plot(x_range, moving_avg,
             color='orange', linewidth=2, label=f'Moving avg (w={window})')

    ax6.set_xlabel('Spacing Index', fontsize=11)
    ax6.set_ylabel('Normalized Spacing', fontsize=11)
    ax6.set_title('Spacing Time Series', fontsize=12)
    ax6.legend()
    ax6.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'pattern_analysis.png'), dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Pattern analysis plot saved to {os.path.join(output_dir, 'pattern_analysis.png')}")

def main():
    """Phase 3 메인 실행"""
    print("=" * 60)
    print("Session 03 - Phase 3: Pattern Exploration")
    print("=" * 60)

    # 경로 설정
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    RESULTS_DIR = os.path.join(BASE_DIR, 'results')
    FIGURES_DIR = os.path.join(BASE_DIR, 'figures')

    # 데이터 로드
    print("\n[Step 1] Loading spacing data...")
    spacings = load_all_spacings(RESULTS_DIR)
    detailed_spacings = load_spacings_detailed(RESULTS_DIR)
    print(f"  Loaded {len(spacings)} spacings")

    # 1. 이상 간격 탐색
    print("\n[Step 2] Finding anomalous spacings...")
    anomalies = find_anomalous_spacings(spacings, threshold=3.0)
    print(f"  Small anomalies (z < -3): {len(anomalies['small'])}")
    print(f"  Large anomalies (z > 3): {len(anomalies['large'])}")

    if anomalies['large']:
        print("\n  Top 5 largest spacings:")
        for a in sorted(anomalies['large'], key=lambda x: -x['z_score'])[:5]:
            print(f"    Index {a['index']}: spacing={a['spacing']:.4f}, z={a['z_score']:.2f}")

    if anomalies['small']:
        print("\n  Top 5 smallest spacings:")
        for a in sorted(anomalies['small'], key=lambda x: x['z_score'])[:5]:
            print(f"    Index {a['index']}: spacing={a['spacing']:.4f}, z={a['z_score']:.2f}")

    # 2. 연속 간격 상관관계
    print("\n[Step 3] Analyzing consecutive spacing correlation...")
    consecutive_corr = analyze_consecutive_correlation(spacings)
    print(f"  Pearson r: {consecutive_corr['pearson']['correlation']:.4f} (p={consecutive_corr['pearson']['p_value']:.4e})")
    print(f"  Spearman ρ: {consecutive_corr['spearman']['correlation']:.4f} (p={consecutive_corr['spearman']['p_value']:.4e})")

    # 3. 높이별 분석
    print("\n[Step 4] Analyzing height dependence...")
    height_analysis = analyze_height_dependence(detailed_spacings)
    print(f"  Height-spacing correlation: {height_analysis['overall_correlation']['pearson']:.4f}")

    # 4. 연속 합 분석
    print("\n[Step 5] Analyzing consecutive sums...")
    triplet_analysis = analyze_consecutive_triplets(spacings)
    print(f"  Pair sum mean: {triplet_analysis['pair_sums']['mean']:.4f} (expected: 2.0)")
    print(f"  Triplet sum mean: {triplet_analysis['triplet_sums']['mean']:.4f} (expected: 3.0)")

    # 5. 시각화
    print("\n[Step 6] Creating pattern plots...")
    create_pattern_plots(spacings, detailed_spacings, anomalies, consecutive_corr,
                        height_analysis, triplet_analysis, FIGURES_DIR)

    # 6. 결과 저장
    print("\n[Step 7] Saving results...")
    results = {
        'anomalies': anomalies,
        'consecutive_correlation': consecutive_corr,
        'height_analysis': height_analysis,
        'triplet_analysis': triplet_analysis
    }

    with open(os.path.join(RESULTS_DIR, 'pattern_analysis.json'), 'w') as f:
        json.dump(results, f, indent=2)
    print(f"  Results saved to {os.path.join(RESULTS_DIR, 'pattern_analysis.json')}")

    print("\n" + "=" * 60)
    print("Phase 3 Complete!")
    print("=" * 60)

    return results

if __name__ == "__main__":
    results = main()
