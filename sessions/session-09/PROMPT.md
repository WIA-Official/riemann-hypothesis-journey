# Session 09: Li's Criterion (Li 기준)

## 🎯 목표
Li's criterion을 검증하여 RH와의 동치성을 확인하고, λₙ > 0 조건을 수치적으로 검증

---

## 📋 미션

### Phase 1: Li 계수 계산
1. λₙ 계산 공식 구현
2. 첫 1,000개 Li 계수 계산
3. 모든 λₙ > 0 검증

### Phase 2: 점근 분석
1. λₙ의 점근 행동 분석
2. n → ∞ 극한
3. 오차 범위

### Phase 3: RH 연결
1. Li's criterion ⟺ RH 증명 검토
2. 계산적 증거 축적
3. 패턴 탐색

---

## 🔧 핵심 코드

### Python - Li 계수 계산
```python
from mpmath import mp, zetazero, zeta, log, gamma, pi, diff
import numpy as np

mp.dps = 50

def li_coefficient_via_zeros(n, num_zeros=1000):
    """
    Li 계수 (영점 공식):
    λₙ = Σ [1 - (1 - 1/ρ)ⁿ]
    
    여기서 합은 모든 비자명 영점 ρ에 대해
    """
    total = mp.mpf(0)
    
    for k in range(1, num_zeros + 1):
        rho = zetazero(k)
        # (1 - 1/ρ)
        term = 1 - 1/rho
        # 1 - (1 - 1/ρ)^n
        contribution = 1 - term**n
        # ρ와 ρ̄ 모두 포함 (실수부만 취함)
        total += contribution.real * 2  # 켤레쌍
    
    return float(total)

def li_coefficient_via_xi(n):
    """
    Li 계수 (ξ 함수 공식):
    λₙ = (1/(n-1)!) × (d^n/ds^n)[s^(n-1) log ξ(s)]|_{s=1}
    
    여기서 ξ(s) = ½s(s-1)π^(-s/2)Γ(s/2)ζ(s)
    """
    def xi(s):
        return 0.5 * s * (s-1) * pi**(-s/2) * gamma(s/2) * zeta(s)
    
    def log_xi(s):
        return log(xi(s))
    
    def s_power_log_xi(s):
        return s**(n-1) * log_xi(s)
    
    # n차 미분 계산
    from mpmath import taylor
    coeffs = taylor(s_power_log_xi, 1, n)
    
    # λₙ = n! × (n번째 Taylor 계수) / (n-1)!
    from math import factorial
    lambda_n = factorial(n) * float(coeffs[n]) / factorial(n-1)
    
    return lambda_n

# Li 계수 계산 (영점 방법)
print("Li 계수 (영점 방법):")
for n in [1, 2, 3, 5, 10, 20, 50, 100]:
    lambda_n = li_coefficient_via_zeros(n, num_zeros=500)
    print(f"  λ_{n} = {lambda_n:.10f} {'> 0 ✓' if lambda_n > 0 else '≤ 0 ✗'}")
```

### Li's Criterion 검증
```python
def verify_li_criterion(max_n=100, num_zeros=1000):
    """
    Li's Criterion:
    RH ⟺ ∀n ≥ 1: λₙ > 0
    
    모든 λₙ이 양수인지 검증
    """
    results = []
    
    for n in range(1, max_n + 1):
        lambda_n = li_coefficient_via_zeros(n, num_zeros)
        results.append({
            'n': n,
            'lambda_n': lambda_n,
            'positive': lambda_n > 0
        })
        
        if n % 10 == 0:
            print(f"n={n}: λₙ = {lambda_n:.8f}")
    
    # 모든 양수인지 확인
    all_positive = all(r['positive'] for r in results)
    negative_indices = [r['n'] for r in results if not r['positive']]
    
    return {
        'all_positive': all_positive,
        'negative_indices': negative_indices,
        'results': results
    }

verification = verify_li_criterion(max_n=50, num_zeros=500)
print(f"\n모든 λₙ > 0: {verification['all_positive']}")
if not verification['all_positive']:
    print(f"음수/영인 인덱스: {verification['negative_indices']}")
```

### 점근 분석
```python
def asymptotic_analysis(max_n=100, num_zeros=1000):
    """
    λₙ의 점근 행동:
    λₙ ~ ½ n log n  (RH 가정 하에)
    
    이 관계 검증
    """
    n_values = list(range(2, max_n + 1))
    lambda_values = [li_coefficient_via_zeros(n, num_zeros) for n in n_values]
    
    # 이론적 예측: ½ n log n
    theoretical = [0.5 * n * np.log(n) for n in n_values]
    
    # 비율 분석
    ratios = [l/t if t != 0 else 0 for l, t in zip(lambda_values, theoretical)]
    
    return {
        'n_values': n_values,
        'lambda_values': lambda_values,
        'theoretical': theoretical,
        'ratios': ratios,
        'mean_ratio': np.mean(ratios[10:]),  # 초기값 제외
        'std_ratio': np.std(ratios[10:])
    }

asymp = asymptotic_analysis(max_n=50, num_zeros=300)
print(f"\nλₙ / (½ n log n) 평균: {asymp['mean_ratio']:.4f}")
print(f"표준편차: {asymp['std_ratio']:.4f}")
```

---

## 📊 분석 포인트

### 1. Li's Criterion 정의
```
1997년 Xian-Jin Li가 증명:

RH ⟺ ∀n ≥ 1: λₙ > 0

여기서 λₙ = Σ_ρ [1 - (1 - 1/ρ)ⁿ]
(합은 모든 비자명 영점에 대해)

또는
λₙ = (1/(n-1)!) [s^(n-1) log ξ(s)]^(n)|_{s=1}
```

### 2. 왜 이것이 중요한가?
```
RH: 무한히 많은 영점에 대한 진술
Li: 무한히 많은 양의 실수에 대한 진술

둘이 동치!

장점:
- 영점 직접 계산 없이 검증 가능 (원리적으로)
- 양수 판정이 영점 위치 판정보다 쉬울 수 있음
- 새로운 접근 방향 제시
```

### 3. 콜라츠 연결
```
콜라츠 mod 3 정리:
"모든 극대값 M ≡ 1 (mod 3)"

Li's criterion:
"모든 λₙ > 0"

둘 다 "모든"에 대한 진술
둘 다 개별 검증 가능
둘 다 패턴 탐색 가능
```

### 4. Keiper-Li 계수
```
λₙ은 Keiper-Li 계수라고도 불림
Keiper (1992)가 먼저 수치 계산
Li (1997)가 RH와의 동치성 증명

알려진 값:
λ₁ = 0.0230957...
λ₂ = 0.0923457...
λ₃ = 0.2075175...
...
```

---

## 📁 출력 파일

```
session-09/
├── PROMPT.md              ← 이 파일
├── li_coefficient.py
├── asymptotic_analysis.py
├── verification.py
├── results/
│   ├── li_coefficients.json
│   ├── asymptotic_fit.json
│   └── verification_result.json
├── figures/
│   ├── li_coefficients.png
│   ├── asymptotic_comparison.png
│   └── positivity_check.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] 첫 100개 λₙ 계산 완료
2. [ ] 모든 λₙ > 0 확인
3. [ ] 점근 행동 λₙ ~ ½ n log n 검증
4. [ ] Li-RH 동치성 문서화

---

## 🔗 연결

- 입력: Session 01 (영점 데이터)
- 출력: Session 12 (종합)
