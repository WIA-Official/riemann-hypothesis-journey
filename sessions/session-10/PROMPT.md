# Session 10: Nyman-Beurling Criterion

## 🎯 목표
Nyman-Beurling 기준을 이해하고 수치적으로 검증하여 RH와의 동치성 확인

---

## 📋 미션

### Phase 1: 기준 이해
1. Nyman-Beurling 조건 공식화
2. Báez-Duarte 강화 버전 이해
3. 힐베르트 공간 L²(0,1) 설정

### Phase 2: 수치적 검증
1. 분수부 함수 ρ(x) = {1/x} 계산
2. 근사 조건 검증
3. 밀집성 분석

### Phase 3: RH 연결
1. 왜 밀집 ⟺ RH인가?
2. 수렴 속도 분석
3. 패턴 탐색

---

## 🔧 핵심 코드

### Python - Nyman-Beurling 기준
```python
import numpy as np
from scipy import integrate
from scipy.linalg import lstsq

def fractional_part(x):
    """분수부: {x} = x - [x]"""
    return x - np.floor(x)

def rho_a(x, a):
    """
    ρₐ(x) = ρ(1/(ax)) = {1/(ax)}
    
    여기서 ρ(y) = y - [y]는 분수부 함수
    """
    if x <= 0 or a <= 0:
        return 0
    y = 1 / (a * x)
    return fractional_part(y)

def chi_01(x):
    """특성함수 χ_{(0,1)}(x)"""
    return 1 if 0 < x < 1 else 0

def nyman_beurling_criterion():
    """
    Nyman (1950), Beurling (1955):
    
    RH ⟺ χ_{(0,1)} ∈ closure of span{ρₐ : a ≥ 1} in L²(0,1)
    
    즉, χ_{(0,1)}가 ρₐ 함수들의 선형결합으로 근사 가능
    """
    explanation = {
        'statement': 'χ_{(0,1)}가 {ρₐ}의 L²(0,1)-폐포에 속함',
        'simplified': '1을 {1/(ax)} 형태 함수들로 무한히 근사 가능',
        'equivalence': 'RH ⟺ 이 밀집 조건'
    }
    return explanation

print("Nyman-Beurling 기준:")
for k, v in nyman_beurling_criterion().items():
    print(f"  {k}: {v}")
```

### 수치적 근사
```python
def approximate_chi(a_values, x_samples=1000):
    """
    χ_{(0,1)}를 ρₐ들의 선형결합으로 근사
    
    min ||χ - Σ cₐ ρₐ||²
    """
    x = np.linspace(0.001, 0.999, x_samples)
    
    # 목표: χ_{(0,1)}(x) = 1 for all x in (0,1)
    target = np.ones(x_samples)
    
    # 기저 함수들: ρₐ(x) for a in a_values
    basis = np.zeros((x_samples, len(a_values)))
    for i, a in enumerate(a_values):
        for j, xi in enumerate(x):
            basis[j, i] = rho_a(xi, a)
    
    # 최소제곱법
    coeffs, residuals, rank, s = lstsq(basis, target)
    
    # 근사 함수
    approximation = basis @ coeffs
    
    # L² 오차
    l2_error = np.sqrt(np.mean((target - approximation)**2))
    
    return {
        'coefficients': coeffs,
        'l2_error': l2_error,
        'approximation': approximation
    }

# a = 1, 2, 3, ..., n으로 근사
for n in [5, 10, 20, 50, 100]:
    a_values = list(range(1, n + 1))
    result = approximate_chi(a_values)
    print(f"n={n}: L² 오차 = {result['l2_error']:.6f}")
```

### Báez-Duarte 강화
```python
def baez_duarte_criterion():
    """
    Báez-Duarte (2003):
    
    RH ⟺ χ_{(0,1)} ∈ closure of span{ρₙ : n ∈ ℕ}
    
    원래: a ≥ 1 (모든 양의 실수)
    강화: n ∈ ℕ (자연수만)
    
    더 강한 조건이지만 여전히 RH와 동치!
    """
    # 자연수 a만 사용
    for max_n in [10, 50, 100, 200]:
        a_values = list(range(1, max_n + 1))
        result = approximate_chi(a_values)
        print(f"자연수 n ≤ {max_n}: L² 오차 = {result['l2_error']:.6f}")

baez_duarte_criterion()
```

### 오차 함수 분석
```python
def error_function_analysis(max_n=100):
    """
    d(n) = ||χ - best_approx_using_{1,...,n}||_{L²}
    
    RH ⟺ d(n) → 0 as n → ∞
    
    수렴 속도 분석
    """
    n_values = list(range(5, max_n + 1, 5))
    errors = []
    
    for n in n_values:
        a_values = list(range(1, n + 1))
        result = approximate_chi(a_values)
        errors.append(result['l2_error'])
    
    # 수렴 속도 분석
    # d(n) ~ C / log(n)^α 형태 가정
    import scipy.optimize as opt
    
    def model(n, C, alpha):
        return C / np.log(n)**alpha
    
    popt, _ = opt.curve_fit(model, n_values, errors, p0=[1, 1])
    C, alpha = popt
    
    return {
        'n_values': n_values,
        'errors': errors,
        'fit_C': C,
        'fit_alpha': alpha,
        'model': f'd(n) ≈ {C:.4f} / log(n)^{alpha:.4f}'
    }

analysis = error_function_analysis()
print(f"\n수렴 속도: {analysis['model']}")
```

---

## 📊 분석 포인트

### 1. 기하학적 해석
```
L²(0,1) = 단위 구간 위 제곱적분 가능 함수의 힐베르트 공간

χ_{(0,1)} = 상수 함수 1 (단위 구간에서)

ρₐ(x) = {1/(ax)} = 분수부 함수

질문: 1을 분수부 함수들로 표현할 수 있는가?

RH 참 ⟺ 무한히 근사 가능
RH 거짓 ⟺ 어떤 양의 거리가 항상 남음
```

### 2. 콜라츠 연결
```
콜라츠: "모든 수가 트리에 속함" (밀집?)
리만-NB: "χ가 ρ들의 폐포에 속함" (밀집!)

비슷한 구조:
- 목표 원소 (1로 수렴 / χ)
- 생성 집합 (콜라츠 트리 / ρₐ들)
- 밀집 조건 (모두 포함 / 근사 가능)
```

### 3. 왜 이것이 RH와 동치?
```
핵심 연결:
Mellin 변환을 통해

ρₐ(x) ↔ ζ(s)/s

1의 근사 가능성 ↔ ζ의 영점 위치

구체적으로:
- 근사 불가능 = ζ(s)/s가 어떤 s에서 폴
- 폴의 위치 = 영점 위치
- 임계선 밖 영점 ⟹ 근사 불가능
```

---

## 📁 출력 파일

```
session-10/
├── PROMPT.md              ← 이 파일
├── nyman_beurling.py
├── approximation.py
├── convergence_analysis.py
├── results/
│   ├── approximation_errors.json
│   ├── coefficients.json
│   └── convergence_rate.json
├── figures/
│   ├── approximation_error.png
│   ├── basis_functions.png
│   └── convergence_rate.png
└── REPORT.md
```

---

## ✅ 성공 기준

1. [ ] Nyman-Beurling 기준 구현
2. [ ] L² 오차 → 0 확인 (n → ∞)
3. [ ] 수렴 속도 분석
4. [ ] RH 연결 문서화

---

## 🔗 연결

- 입력: 없음 (독립적)
- 출력: Session 12 (종합)
