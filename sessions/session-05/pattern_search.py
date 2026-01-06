"""
Session 05 - Phase 3: Pattern Search & Higher-Order Correlations
==================================================================

쌍 상관에서의 이상값 탐색, 높이별 상관 변화, 3중/4중 상관 분석
"""

import numpy as np
import json
import matplotlib.pyplot as plt
from datetime import datetime
from scipy import stats


def load_correlation_data():
    """Phase 1 데이터 로드"""
    print("Loading correlation data...")

    with open('results/correlation_data.json', 'r') as f:
        data = json.load(f)

    zeros = np.array(data['zeros']['original'][:50])  # 일부만 저장됨
    normalized = np.array(data['zeros']['normalized'][:50])
    alpha = np.array(data['pair_correlation']['alpha'])
    R2 = np.array(data['pair_correlation']['R2'])

    print(f"✓ Loaded data: {len(zeros)} zeros, {len(alpha)} alpha points")
    return zeros, normalized, alpha, R2


def detect_anomalies(alpha, R2, threshold=3.0):
    """
    쌍 상관에서의 이상값 탐색

    Z-score 방법 사용: |z| > threshold인 점들
    """
    print("\n" + "="*60)
    print("Anomaly Detection in Pair Correlation")
    print("="*60)

    # GUE 예측값
    def gue_prediction(a):
        if abs(a) < 1e-10:
            return 0
        elif abs(a) <= 1:
            sinc = np.sin(np.pi * a) / (np.pi * a)
            return 1 - sinc**2
        else:
            return 1

    R2_gue = np.array([gue_prediction(a) for a in alpha])
    residuals = R2 - R2_gue

    # Z-score 계산
    mean_residual = np.mean(residuals)
    std_residual = np.std(residuals)
    z_scores = (residuals - mean_residual) / (std_residual + 1e-10)

    # 이상값 찾기
    anomaly_mask = np.abs(z_scores) > threshold
    anomaly_indices = np.where(anomaly_mask)[0]

    print(f"Threshold: {threshold} σ")
    print(f"Total anomalies found: {len(anomaly_indices)}")

    anomalies = []
    if len(anomaly_indices) > 0:
        print(f"\nTop 10 anomalies:")
        # Z-score 절댓값으로 정렬
        sorted_indices = anomaly_indices[np.argsort(np.abs(z_scores[anomaly_indices]))[::-1]]

        for i, idx in enumerate(sorted_indices[:10]):
            anomaly = {
                'alpha': float(alpha[idx]),
                'R2_observed': float(R2[idx]),
                'R2_expected': float(R2_gue[idx]),
                'residual': float(residuals[idx]),
                'z_score': float(z_scores[idx])
            }
            anomalies.append(anomaly)

            print(f"  {i+1}. α={anomaly['alpha']:.4f}, "
                  f"R₂={anomaly['R2_observed']:.4f}, "
                  f"expected={anomaly['R2_expected']:.4f}, "
                  f"z={anomaly['z_score']:.2f}")

    result = {
        'threshold_sigma': float(threshold),
        'n_anomalies': int(len(anomaly_indices)),
        'anomaly_rate': float(len(anomaly_indices) / len(alpha)),
        'top_anomalies': anomalies
    }

    return result


def correlation_by_height(zeros, normalized):
    """
    높이별 상관 변화 분석

    영점의 높이에 따라 쌍 상관이 어떻게 변하는지 분석
    """
    print("\n" + "="*60)
    print("Correlation by Zero Height")
    print("="*60)

    # 영점을 높이별로 구간 나누기
    height_ranges = [
        (0, 50, "Low (0-50)"),
        (50, 100, "Mid-Low (50-100)"),
        (100, 200, "Mid (100-200)"),
        (200, 500, "High (200-500)")
    ]

    results = {}

    print("Note: Need full zero data for accurate analysis")
    print("Currently using limited sample from Phase 1\n")

    # 현재 available 데이터로 간단한 분석
    if len(zeros) > 0:
        mean_height = np.mean(zeros)
        std_height = np.std(zeros)
        min_height = np.min(zeros)
        max_height = np.max(zeros)

        results['sample_stats'] = {
            'n_zeros': int(len(zeros)),
            'mean_height': float(mean_height),
            'std_height': float(std_height),
            'min_height': float(min_height),
            'max_height': float(max_height)
        }

        print(f"Sample statistics (first 50 zeros):")
        print(f"  Range: {min_height:.2f} - {max_height:.2f}")
        print(f"  Mean: {mean_height:.2f} ± {std_height:.2f}")

    return results


def triple_correlation(normalized):
    """
    3중 상관 분석

    R₃(α, β) = 3개 영점의 상관
    """
    print("\n" + "="*60)
    print("Triple Correlation Analysis (R₃)")
    print("="*60)

    if len(normalized) < 3:
        print("⚠ Insufficient data for triple correlation")
        return None

    # 간단한 3중 상관: 연속 3개 영점의 간격 분포
    triple_spacings = []

    for i in range(len(normalized) - 2):
        s1 = normalized[i+1] - normalized[i]
        s2 = normalized[i+2] - normalized[i+1]
        triple_spacings.append((s1, s2))

    triple_spacings = np.array(triple_spacings)

    if len(triple_spacings) > 0:
        print(f"Computed {len(triple_spacings)} triple spacing pairs")
        print(f"Mean s₁: {np.mean(triple_spacings[:, 0]):.4f}")
        print(f"Mean s₂: {np.mean(triple_spacings[:, 1]):.4f}")

        # 상관계수
        correlation = np.corrcoef(triple_spacings[:, 0], triple_spacings[:, 1])[0, 1]
        print(f"Correlation(s₁, s₂): {correlation:.4f}")

        result = {
            'n_triples': int(len(triple_spacings)),
            'mean_s1': float(np.mean(triple_spacings[:, 0])),
            'mean_s2': float(np.mean(triple_spacings[:, 1])),
            'std_s1': float(np.std(triple_spacings[:, 0])),
            'std_s2': float(np.std(triple_spacings[:, 1])),
            'correlation_s1_s2': float(correlation),
            'sample_data': [
                {'s1': float(s[0]), 's2': float(s[1])}
                for s in triple_spacings[:20]  # 처음 20개만
            ]
        }

        return result

    return None


def quadruple_correlation(normalized):
    """
    4중 상관 분석

    R₄(α, β, γ) = 4개 영점의 상관
    """
    print("\n" + "="*60)
    print("Quadruple Correlation Analysis (R₄)")
    print("="*60)

    if len(normalized) < 4:
        print("⚠ Insufficient data for quadruple correlation")
        return None

    # 연속 4개 영점의 간격 분포
    quad_spacings = []

    for i in range(len(normalized) - 3):
        s1 = normalized[i+1] - normalized[i]
        s2 = normalized[i+2] - normalized[i+1]
        s3 = normalized[i+3] - normalized[i+2]
        quad_spacings.append((s1, s2, s3))

    quad_spacings = np.array(quad_spacings)

    if len(quad_spacings) > 0:
        print(f"Computed {len(quad_spacings)} quadruple spacing triplets")
        print(f"Mean s₁: {np.mean(quad_spacings[:, 0]):.4f}")
        print(f"Mean s₂: {np.mean(quad_spacings[:, 1]):.4f}")
        print(f"Mean s₃: {np.mean(quad_spacings[:, 2]):.4f}")

        # 전체 상관 행렬
        corr_matrix = np.corrcoef(quad_spacings.T)

        print(f"\nCorrelation matrix:")
        print(f"       s₁      s₂      s₃")
        for i, label in enumerate(['s₁', 's₂', 's₃']):
            print(f"{label}  ", end="")
            for j in range(3):
                print(f"{corr_matrix[i, j]:7.4f} ", end="")
            print()

        result = {
            'n_quadruples': int(len(quad_spacings)),
            'mean_s1': float(np.mean(quad_spacings[:, 0])),
            'mean_s2': float(np.mean(quad_spacings[:, 1])),
            'mean_s3': float(np.mean(quad_spacings[:, 2])),
            'correlation_matrix': corr_matrix.tolist(),
            'sample_data': [
                {'s1': float(s[0]), 's2': float(s[1]), 's3': float(s[2])}
                for s in quad_spacings[:20]
            ]
        }

        return result

    return None


def create_phase3_visualizations(alpha, R2, anomaly_result, triple_result,
                                 quad_result, output_dir='figures'):
    """Phase 3 시각화"""
    print("\n" + "="*60)
    print("Creating Phase 3 Visualizations")
    print("="*60)

    # Figure 1: Anomaly detection
    plt.figure(figsize=(14, 10))

    # 상단: Residual plot with anomalies
    plt.subplot(3, 1, 1)

    def gue_prediction(a):
        if abs(a) < 1e-10:
            return 0
        elif abs(a) <= 1:
            sinc = np.sin(np.pi * a) / (np.pi * a)
            return 1 - sinc**2
        else:
            return 1

    R2_gue = np.array([gue_prediction(a) for a in alpha])
    residuals = R2 - R2_gue

    plt.scatter(alpha, residuals, s=30, alpha=0.5, c='blue', label='Residuals')

    # Anomalies 표시
    if 'top_anomalies' in anomaly_result and len(anomaly_result['top_anomalies']) > 0:
        anomaly_alphas = [a['alpha'] for a in anomaly_result['top_anomalies']]
        anomaly_residuals = [a['residual'] for a in anomaly_result['top_anomalies']]
        plt.scatter(anomaly_alphas, anomaly_residuals, s=100, c='red',
                   marker='x', linewidths=2, label='Anomalies')

    plt.axhline(y=0, color='black', linestyle='-', linewidth=0.8)
    plt.xlabel('α', fontsize=11)
    plt.ylabel('Residual (R₂ - R₂_GUE)', fontsize=11)
    plt.title('Anomaly Detection in Pair Correlation', fontsize=13, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)

    # 중단: Z-score distribution
    plt.subplot(3, 1, 2)
    mean_res = np.mean(residuals)
    std_res = np.std(residuals)
    z_scores = (residuals - mean_res) / (std_res + 1e-10)

    plt.hist(z_scores, bins=50, alpha=0.7, edgecolor='black', density=True)

    # 정규분포 오버레이
    x = np.linspace(-5, 5, 100)
    plt.plot(x, stats.norm.pdf(x), 'r-', linewidth=2, label='Normal(0,1)')

    plt.axvline(x=3, color='red', linestyle='--', alpha=0.5, label='3σ threshold')
    plt.axvline(x=-3, color='red', linestyle='--', alpha=0.5)

    plt.xlabel('Z-score', fontsize=11)
    plt.ylabel('Density', fontsize=11)
    plt.title('Z-score Distribution of Residuals', fontsize=13, fontweight='bold')
    plt.legend(fontsize=10)
    plt.grid(True, alpha=0.3)

    # 하단: QQ plot
    plt.subplot(3, 1, 3)
    stats.probplot(z_scores, dist="norm", plot=plt)
    plt.title('Q-Q Plot (Normality Check)', fontsize=13, fontweight='bold')
    plt.grid(True, alpha=0.3)

    plt.tight_layout()
    filename1 = f"{output_dir}/phase3_anomaly_detection.png"
    plt.savefig(filename1, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {filename1}")
    plt.close()

    # Figure 2: Triple and Quadruple correlation
    if triple_result or quad_result:
        fig = plt.figure(figsize=(14, 6))

        if triple_result:
            plt.subplot(1, 2, 1)
            triple_data = np.array([[d['s1'], d['s2']]
                                   for d in triple_result['sample_data']])

            plt.scatter(triple_data[:, 0], triple_data[:, 1],
                       s=50, alpha=0.6, edgecolors='black')
            plt.xlabel('s₁ (first spacing)', fontsize=11)
            plt.ylabel('s₂ (second spacing)', fontsize=11)
            plt.title(f'Triple Correlation (R₃)\nρ={triple_result["correlation_s1_s2"]:.3f}',
                     fontsize=12, fontweight='bold')
            plt.grid(True, alpha=0.3)
            plt.axhline(y=1, color='red', linestyle='--', alpha=0.3, label='Expected mean')
            plt.axvline(x=1, color='red', linestyle='--', alpha=0.3)
            plt.legend(fontsize=9)

        if quad_result:
            plt.subplot(1, 2, 2)

            # Correlation heatmap
            corr_mat = np.array(quad_result['correlation_matrix'])
            im = plt.imshow(corr_mat, cmap='coolwarm', vmin=-1, vmax=1)

            plt.colorbar(im, label='Correlation')
            plt.xticks([0, 1, 2], ['s₁', 's₂', 's₃'])
            plt.yticks([0, 1, 2], ['s₁', 's₂', 's₃'])
            plt.title('Quadruple Correlation Matrix (R₄)',
                     fontsize=12, fontweight='bold')

            # 값 표시
            for i in range(3):
                for j in range(3):
                    plt.text(j, i, f'{corr_mat[i, j]:.3f}',
                            ha='center', va='center', fontsize=10)

        plt.tight_layout()
        filename2 = f"{output_dir}/phase3_higher_order_correlation.png"
        plt.savefig(filename2, dpi=150, bbox_inches='tight')
        print(f"✓ Saved: {filename2}")
        plt.close()

    print("✓ Phase 3 visualizations complete")


def save_phase3_results(anomaly_result, height_result, triple_result,
                        quad_result, output_dir='results'):
    """Phase 3 결과 저장"""
    print("\nSaving Phase 3 results...")

    results = {
        'metadata': {
            'timestamp': datetime.now().isoformat(),
            'phase': 'Phase 3 - Pattern Search & Higher-Order Correlations'
        },
        'anomaly_detection': anomaly_result,
        'height_analysis': height_result,
        'triple_correlation': triple_result,
        'quadruple_correlation': quad_result
    }

    filename = f"{output_dir}/phase3_patterns.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"✓ Saved: {filename}")


def main():
    """Phase 3 메인"""
    print("="*70)
    print("Session 05 - Phase 3: Pattern Search & Higher-Order Correlations")
    print("="*70)

    # 1. 데이터 로드
    zeros, normalized, alpha, R2 = load_correlation_data()

    # 2. 이상값 탐색
    anomaly_result = detect_anomalies(alpha, R2, threshold=3.0)

    # 3. 높이별 상관 변화
    height_result = correlation_by_height(zeros, normalized)

    # 4. 3중 상관
    triple_result = triple_correlation(normalized)

    # 5. 4중 상관
    quad_result = quadruple_correlation(normalized)

    # 6. 시각화
    create_phase3_visualizations(alpha, R2, anomaly_result,
                                triple_result, quad_result)

    # 7. 결과 저장
    save_phase3_results(anomaly_result, height_result,
                       triple_result, quad_result)

    print("\n" + "="*70)
    print("PHASE 3 SUMMARY")
    print("="*70)
    print(f"✓ Anomalies detected: {anomaly_result['n_anomalies']}")
    if triple_result:
        print(f"✓ Triple correlation: ρ={triple_result['correlation_s1_s2']:.4f}")
    if quad_result:
        print(f"✓ Quadruple correlation matrix computed")
    print(f"✓ Visualizations and results saved")
    print("\n" + "="*70)
    print("Phase 3 Complete!")
    print("="*70)


if __name__ == '__main__':
    main()
