# Session 05: Montgomery 쌍 상관 (Pair Correlation)

## 🎯 목표
리만 영점들 사이의 쌍 상관(pair correlation)을 분석하고, GUE(Gaussian Unitary Ensemble)와의 일치를 검증

---

## 📋 미션

### Phase 1: 쌍 상관 함수 계산
1. 정규화된 영점 쌍 상관 계산
2. Montgomery 공식과 비교
3. Odlyzko 데이터와 교차 검증

### Phase 2: GUE 비교
1. 랜덤 행렬 이론 예측값 계산
2. 실제 영점 데이터와 비교
3. 오차 분석

### Phase 3: 패턴 탐색
1. 쌍 상관에서의 이상값 탐색
2. 높이별 상관 변화
3. 3중, 4중 상관 분석

---

## 🔧 핵심 코드

### Python - 쌍 상관 계산
```python
import numpy as np
from mpmath import zetazero, mp

mp.dps = 25

def get_normalized_zeros(n):
    """정규화된 영점 높이 반환"""
    zeros = [float(zetazero(i).imag) for i in range(1, n+1)]
    
    # 정규화: 평균 간격이 1이 되도록
    normalized = []
    for i, gamma in enumerate(zeros):
        # 정규화: γ̃ = γ × log(γ)/(2π)
        gamma_tilde = gamma * np.log(gamma) / (2 * np.pi)
        normalized.append(gamma_tilde)
    
    return normalized

def pair_correlation(zeros, alpha_range=(-4, 4), bins=100):
    """쌍 상관 함수 R₂(α) 계산"""
    n = len(zeros)
    differences = []
    
    for i in range(n):
        for j in range(i+1, n):
            diff = zeros[j] - zeros[i]
            if alpha_range[0] <= diff <= alpha_range[1]:
                differences.append(diff)
    
    hist, bin_edges = np.histogram(differences, bins=bins, 
                                    range=alpha_range, density=True)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    return bin_centers, hist

# 영점 계산 및 쌍 상관
zeros = get_normalized_zeros(5000)
alpha, R2 = pair_correlation(zeros)
```

### Montgomery 공식
```python
def montgomery_formula(alpha):
    """
    Montgomery 쌍 상관 추측:
    R₂(α) = 1 - (sin(πα)/(πα))² for |α| ≤ 1
    R₂(α) = 1 for |α| > 1
    
    이것이 GUE와 일치!
    """
    if abs(alpha) < 1e-10:
        return 0
    elif abs(alpha) <= 1:
        sinc = np.sin(np.pi * alpha) / (np.pi * alpha)
        return 1 - sinc**2
    else:
        return 1

# 이론값 계산
alpha_theory = np.linspace(-4, 4, 1000)
R2_theory = [montgomery_formula(a) for a in alpha_theory]

# 비교 시각화
import matplotlib.pyplot as plt

plt.figure(figsize=(10, 6))
plt.plot(alpha_theory, R2_theory, 'r-', label='Montgomery (GUE)', linewidth=2)
plt.bar(alpha, R2, width=0.08, alpha=0.5, label='Computed')
plt.xlabel('α (normalized spacing)')
plt.ylabel('R₂(α)')
plt.title('Pair Correlation: Riemann Zeros vs GUE')
plt.legend()
plt.grid(True)
plt.savefig('pair_correlation.png')
```

### GUE 연결 분석
```python
def gue_sine_kernel(x):
    """
    GUE sine kernel: K(x) = sin(πx)/(πx)
    쌍 상관: 1 - K(x)²
    """
    if abs(x) < 1e-10:
        return 1.0
    return np.sin(np.pi * x) / (np.pi * x)

def gue_pair_correlation(alpha):
    """GUE 쌍 상관 함수"""
    return 1 - gue_sine_kernel(alpha)**2

# GUE vs 실제 데이터 오차 계산
def compute_error(alpha_computed, R2_computed, sample_points=100):
    """GUE 예측값과의 오차"""
    errors = []
    for a, r in zip(alpha_computed, R2_computed):
        expected = gue_pair_correlation(a)
        error = abs(r - expected)
        errors.append(error)
    
    return {
        'mean_error': np.mean(errors),
        'max_error': np.max(errors),
        'std_error': np.std(errors)
    }

error_stats = compute_error(alpha, R2)
print(f"평균 오차: {error_stats['mean_error']:.6f}")
print(f"최대 오차: {error_stats['max_error']:.6f}")
```

---

## 📊 분석 포인트

### 1. Montgomery-Odlyzko Law
```
1973년 Montgomery가 발견:
리만 영점의 쌍 상관 = GUE 랜덤 행렬의 고유값 상관

이것은 왜 중요한가?
- 영점이 "임의"가 아니라 특정 구조를 가짐
- 양자 카오스 시스템과 연결
- 해밀토니안의 고유값처럼 행동

Hilbert-Pólya 추측:
"리만 영점 = 자기수반 연산자의 고유값"
→ GUE 연결이 이 추측을 지지
```

### 2. 영점 반발 (Level Repulsion)
```
R₂(0) = 0: 영점들이 서로 "밀어냄"
→ 두 영점이 매우 가까이 있을 확률 ≈ 0

이것이 RH의 핵심 메커니즘?
→ 임계선에서 벗어나면 반발 규칙 위반?
```

### 3. 콜라츠 연결
```
콜라츠: 연속 쌍 (n, n+1)이 3단계 만에 합류
리만: 연속 영점 쌍의 "합류" 패턴?

탐색:
- (γₙ, γₙ₊₁)의 "병합" 규칙
- 영점 3중 상관
- 영점 클러스터 분석
```

---

## 📁 출력 파일

```
session-05/
├── PROMPT.md              ← 이 파일
├── pair_correlation.py
├── gue_comparison.py
├── pattern_search.py
├── results/
│   ├── correlation_data.json
│   ├── gue_comparison.json
│   └── anomalies.json
├── figures/
│   ├── pair_correlation.png
│   ├── gue_overlay.png
│   └── level_repulsion.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] 쌍 상관 함수 계산 완료
2. [ ] GUE 오차 < 5%
3. [ ] Level repulsion 확인 (R₂(0) ≈ 0)
4. [ ] 시각화 완료

---

## 🔗 연결

- 입력: Session 01 (영점), Session 03 (간격)
- 출력: Session 06 (소수 연결), Session 12 (종합)
