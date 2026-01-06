# Session 03: 영점 간격 통계 (Zero Spacing Statistics)

## 🎯 목표
연속 영점 사이의 간격을 분석하여 규칙성을 찾고, 간격 분포가 GUE(Gaussian Unitary Ensemble)와 일치하는지 검증

---

## 📋 미션

### Phase 1: 기본 간격 분석
1. 연속 영점 간격 계산: δₙ = γₙ₊₁ - γₙ
2. 정규화 간격: δ̃ₙ = δₙ × (log γₙ) / (2π)
3. 간격 분포 히스토그램

### Phase 2: GUE 비교
1. Wigner surmise: P(s) = (32/π²)s² exp(-4s²/π)
2. 영점 간격 분포와 GUE 비교
3. 오차 분석

### Phase 3: 패턴 탐색
1. 이상 간격 탐색 (극단적으로 작거나 큰 간격)
2. 간격 연속성 분석 (δₙ, δₙ₊₁ 관계)
3. 높이별 간격 변화

---

## 🔧 핵심 코드

### Python
```python
import numpy as np
from mpmath import zetazero, mp
from scipy import stats

mp.dps = 25

def get_normalized_spacings(n):
    """정규화된 영점 간격 계산"""
    zeros = [zetazero(i) for i in range(1, n+2)]
    heights = [float(z.imag) for z in zeros]
    
    spacings = []
    for i in range(len(heights) - 1):
        gamma = heights[i]
        delta = heights[i+1] - heights[i]
        # 정규화: 평균 간격이 1이 되도록
        normalized = delta * np.log(gamma) / (2 * np.pi)
        spacings.append(normalized)
    
    return spacings

# 10,000개 영점의 간격
spacings = get_normalized_spacings(10000)

# GUE Wigner surmise
def wigner_surmise(s):
    """P(s) = (32/π²)s² exp(-4s²/π)"""
    return (32 / np.pi**2) * s**2 * np.exp(-4 * s**2 / np.pi)

# 비교
s_range = np.linspace(0, 3, 100)
theoretical = wigner_surmise(s_range)

# 히스토그램
hist, bins = np.histogram(spacings, bins=50, density=True)
bin_centers = (bins[:-1] + bins[1:]) / 2

# χ² 검정
chi2, p_value = stats.chisquare(
    hist[:len(theoretical)], 
    wigner_surmise(bin_centers[:len(hist)])
)
print(f"χ² = {chi2:.4f}, p-value = {p_value:.4f}")
```

### 이상 간격 탐색
```python
def find_anomalous_spacings(spacings, threshold=3):
    """평균에서 크게 벗어난 간격 탐색"""
    mean = np.mean(spacings)
    std = np.std(spacings)
    
    anomalies = []
    for i, s in enumerate(spacings):
        z_score = abs(s - mean) / std
        if z_score > threshold:
            anomalies.append({
                'index': i,
                'spacing': s,
                'z_score': z_score
            })
    
    return anomalies

anomalies = find_anomalous_spacings(spacings)
print(f"이상 간격 수: {len(anomalies)}")
```

---

## 📊 분석 포인트

### 1. GUE 연결 (Montgomery-Odlyzko Law)
```
1973년 Montgomery: 영점 쌍 상관이 랜덤 행렬과 연결
1987년 Odlyzko: 수치적으로 확인

의미:
- 영점 분포가 "랜덤"이 아니라 특정 구조를 가짐
- 이 구조가 RH와 관련
- 양자 카오스와 연결
```

### 2. 간격 level repulsion
```
영점들이 서로 "반발"하여 일정 거리 유지
P(s) → 0 as s → 0

이것이 RH가 참인 이유의 힌트?
```

### 3. 콜라츠 연결
```
콜라츠: 연속 쌍 (n, n+1)이 정확히 3단계 만에 합류
리만: 연속 영점 (γₙ, γₙ₊₁)의 간격에 유사한 규칙?

탐색:
- δₙ ≡ ? (mod something)
- δₙ + δₙ₊₁ 패턴
- 3연속 간격 관계
```

---

## 📁 출력 파일

```
session-03/
├── PROMPT.md              ← 이 파일
├── spacing_analysis.py
├── gue_comparison.py
├── anomaly_detection.py
├── results/
│   ├── spacings_10k.json
│   ├── gue_comparison.json
│   └── anomalies.json
├── figures/
│   ├── spacing_histogram.png
│   ├── gue_overlay.png
│   └── consecutive_correlation.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] 정규화 간격 평균 ≈ 1
2. [ ] GUE와의 χ² 검정 통과 (p > 0.05)
3. [ ] 이상 간격 분석 완료
4. [ ] 간격 분포 시각화

---

## 🔗 연결

- 입력: Session 01 (영점 데이터)
- 출력: Session 05 (쌍 상관)
