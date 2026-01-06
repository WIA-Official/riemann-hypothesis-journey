# Session 02: 영점 분포 패턴 (Zero Distribution Patterns)

## 🎯 목표
리만 영점의 분포에서 숨겨진 패턴을 발견하고, 왜 모든 영점이 임계선 위에 있는지 규명

---

## 📋 미션

### Phase 1: 기본 분포 분석
1. 영점의 허수부 분포 분석
2. 영점 밀도 함수 검증: N(T) ≈ (T/2π) log(T/2πe)
3. 높이별 영점 밀도 변화

### Phase 2: 패턴 탐색 (형님 방식)
1. 영점 허수부의 mod 연산 패턴
2. 연속 영점 간의 규칙성
3. 특수 영점 (Gram point 근처)

### Phase 3: 통계적 분석
1. 영점 분포의 정규성 검정
2. 자기상관 분석
3. 푸리에 분석

---

## 🔧 핵심 코드

### Python
```python
import numpy as np
from mpmath import zetazero, mp
import matplotlib.pyplot as plt

mp.dps = 25

# 영점 허수부 추출
def get_zero_heights(n):
    """첫 n개 영점의 허수부(높이) 추출"""
    return [float(zetazero(i).imag) for i in range(1, n+1)]

heights = get_zero_heights(10000)

# 영점 밀도 함수 검증
def theoretical_count(T):
    """N(T) = (T/2π) log(T/2πe) + O(log T)"""
    import math
    if T <= 0:
        return 0
    return (T / (2 * math.pi)) * math.log(T / (2 * math.pi * math.e))

# 실제 vs 이론 비교
T_values = [100, 1000, 10000]
for T in T_values:
    actual = sum(1 for h in heights if h <= T)
    theoretical = theoretical_count(T)
    print(f"T={T}: 실제={actual}, 이론={theoretical:.1f}, 오차={abs(actual-theoretical):.1f}")

# 허수부 mod 패턴 분석 (콜라츠에서 효과적이었음)
def analyze_mod_pattern(heights, modulus):
    """허수부를 특정 수로 나눈 나머지 분포"""
    remainders = [h % modulus for h in heights]
    return np.histogram(remainders, bins=modulus)

# mod 3, mod 6, mod 2π 분석
for mod in [3, 6, 2*np.pi]:
    hist, bins = analyze_mod_pattern(heights, mod)
    print(f"mod {mod}: 분포={hist}")
```

### 시각화
```python
# 영점 분포 시각화
plt.figure(figsize=(15, 5))

# 1. 영점 높이 분포
plt.subplot(1, 3, 1)
plt.hist(heights, bins=50, edgecolor='black')
plt.xlabel('Height (Im)')
plt.ylabel('Count')
plt.title('Zero Height Distribution')

# 2. 연속 영점 간격
gaps = np.diff(heights)
plt.subplot(1, 3, 2)
plt.hist(gaps, bins=50, edgecolor='black')
plt.xlabel('Gap')
plt.ylabel('Count')
plt.title('Consecutive Zero Gaps')

# 3. 밀도 함수 비교
T_range = np.linspace(10, max(heights), 100)
actual_counts = [sum(1 for h in heights if h <= T) for T in T_range]
theoretical_counts = [theoretical_count(T) for T in T_range]

plt.subplot(1, 3, 3)
plt.plot(T_range, actual_counts, 'b-', label='Actual')
plt.plot(T_range, theoretical_counts, 'r--', label='Theoretical')
plt.xlabel('T')
plt.ylabel('N(T)')
plt.title('Zero Counting Function')
plt.legend()

plt.tight_layout()
plt.savefig('zero_distribution.png')
```

---

## 📊 분석 포인트

### 1. 리만-폰 망골트 공식 검증
```
N(T) = (T/2π) log(T/2πe) + S(T) + O(1)

여기서 S(T)는 진동 항 (영점 분포의 "잡음")
S(T)의 특성이 RH와 관련됨
```

### 2. 콜라츠 스타일 패턴 분석
```
콜라츠: 극대값 M ≡ 1 (mod 3)
리만: 영점 허수부에 유사한 mod 패턴이 있는가?

시도할 것:
- γₙ mod 2π 분포
- γₙ mod log(n) 분포  
- (γₙ₊₁ - γₙ) mod k 분포
```

### 3. 몽고메리 쌍 상관
```
영점 간의 상관 함수가 랜덤 행렬 이론(GUE)과 일치
→ 왜? 이 연결고리가 핵심
```

---

## 📁 출력 파일

```
session-02/
├── PROMPT.md              ← 이 파일
├── distribution_analysis.py
├── pattern_search.py
├── results/
│   ├── density_comparison.json
│   ├── mod_patterns.json
│   └── statistics.json
├── figures/
│   ├── zero_distribution.png
│   └── pattern_heatmap.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] N(T) 공식 검증 (오차 < 1%)
2. [ ] 새로운 mod 패턴 발견
3. [ ] 영점 분포 시각화 완료
4. [ ] 통계적 이상값 없음

---

## 🔗 연결

- 입력: Session 01 (영점 데이터)
- 출력: Session 05 (쌍 상관), Session 06 (소수 연결)
