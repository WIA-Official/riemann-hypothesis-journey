# Sorry 분석: Li's Criterion 형식화의 빈틈들

**Session 15 - 리만 가설 Lean4 형식화**
**날짜**: 2026-01-05

---

## 1. Sorry 개요

### 1.1 전체 통계

```
파일별 sorry 수:
─────────────────────────────────────
Basic.lean        │ 8개
Lambda1.lean      │ 9개
Asymptotic.lean   │ 10개
Positivity.lean   │ 11개
Main.lean         │ 3개 (재사용)
─────────────────────────────────────
총 sorry          │ 41개
```

### 1.2 분류

| 분류 | 개수 | 설명 |
|-----|------|------|
| 정의 (Definition) | 4 | 무한 합, 상수 등 |
| 핵심 정리 | 8 | Li's Criterion 관련 |
| 보조 정리 | 15 | 중간 단계들 |
| 계산/검증 | 14 | 수치, 부등식 |

---

## 2. 상세 분석

### 2.1 Basic.lean의 Sorry들

#### Sorry 1: `liCoefficient` 정의

```lean
noncomputable def liCoefficient (n : ℕ) : ℂ :=
  sorry  -- ⚠️ 핵심!
```

**빈틈 분석**:
- 무한 합 Σ_ρ [1 - (1 - 1/ρ)ⁿ]의 형식화
- 필요 조건:
  1. 영점의 열거 가능성 (Countable ZetaZero)
  2. 합의 절대 수렴 증명
  3. 순서 독립성 (무조건 수렴)

**해결 방향**:
```lean
-- 가능한 접근법
noncomputable def liCoefficient (n : ℕ) : ℂ :=
  ∑' (ρ : ZetaZero), liTerm n ρ
  -- tsum 사용, Summable 인스턴스 필요
```

**필요한 Mathlib**:
- `Topology.Algebra.InfiniteSum.Basic`
- `NumberTheory.ZetaFunction`

**난이도**: ⭐⭐⭐⭐⭐ (매우 높음)

---

#### Sorry 2: `lis_criterion`

```lean
theorem lis_criterion :
  RH ↔ ∀ n : ℕ, n ≥ 1 → (liCoefficient n).re > 0 := by
  sorry
```

**빈틈 분석**:
- Li(1997)의 주요 정리 형식화
- 두 방향 모두 비자명

**해결 방향**:
```lean
theorem lis_criterion :
  RH ↔ ∀ n : ℕ, n ≥ 1 → (liCoefficient n).re > 0 := by
  constructor
  · exact rh_implies_li_positive  -- 방향 1
  · exact li_positive_implies_rh   -- 방향 2 (핵심!)
```

**난이도**: ⭐⭐⭐⭐⭐ (매우 높음)

---

#### Sorry 3: `zeta_zero_conj`

```lean
lemma zeta_zero_conj (ρ : ZetaZero) :
  ∃ ρ' : ZetaZero, ρ'.val = conj ρ.val := by
  sorry
```

**빈틈 분석**:
- ζ 함수의 함수방정식에서 따라옴
- 상대적으로 표준적인 결과

**해결 방향**:
- Mathlib의 `riemannZeta_neg_nat_eq_bernoulli` 등 활용
- 함수방정식 ζ(s) = ... 의 형식화

**난이도**: ⭐⭐⭐ (중간)

---

### 2.2 Lambda1.lean의 Sorry들

#### Sorry 4: `one_over_zero_re`

```lean
lemma one_over_zero_re (ρ : ZetaZero) :
  (1 / ρ.val).re = ρ.val.re / (ρ.val.re^2 + ρ.val.im^2) := by
  sorry
```

**빈틈 분석**:
- 복소수 나눗셈의 실수부 공식
- Mathlib에 이미 있을 가능성 높음

**해결 방향**:
```lean
lemma one_over_zero_re (ρ : ZetaZero) :
  (1 / ρ.val).re = ρ.val.re / (ρ.val.re^2 + ρ.val.im^2) := by
  simp only [div_re, one_re, one_im, mul_zero, sub_zero,
             normSq_eq_abs, Complex.abs_apply]
  ring
```

**난이도**: ⭐⭐ (낮음)

---

#### Sorry 5: `one_over_zero_re_pos`

```lean
lemma one_over_zero_re_pos (ρ : ZetaZero) :
  (1 / ρ.val).re > 0 := by
  ...
  sorry
```

**빈틈 분석**:
- σ > 0이고 σ² + t² > 0이므로 σ/(σ² + t²) > 0
- 증명의 대부분이 이미 작성됨

**해결 방향**:
```lean
lemma one_over_zero_re_pos (ρ : ZetaZero) :
  (1 / ρ.val).re > 0 := by
  rw [one_over_zero_re]
  apply div_pos ρ.re_pos
  apply add_pos_of_pos_of_nonneg (sq_pos_of_pos ρ.re_pos) (sq_nonneg _)
```

**난이도**: ⭐⭐ (낮음)

---

#### Sorry 6: `lambda1_positive`

```lean
theorem lambda1_positive : (liCoefficient 1).re > 0 := by
  sorry
```

**빈틈 분석**:
- 개별 항이 양수이므로 무한 합도 양수
- 수렴 합의 양수성 필요

**해결 방향**:
```lean
-- 핵심 보조 정리 필요
lemma tsum_re_pos_of_pos (f : ZetaZero → ℂ)
  (hpos : ∀ ρ, (f ρ).re > 0) (hsum : Summable f) :
  (∑' ρ, f ρ).re > 0 := by
  -- 양수 항의 합이 양수
  sorry

theorem lambda1_positive : (liCoefficient 1).re > 0 := by
  apply tsum_re_pos_of_pos
  · exact one_over_zero_re_pos
  · exact liCoefficient1_summable  -- 수렴성 필요
```

**난이도**: ⭐⭐⭐⭐ (높음)

---

### 2.3 Asymptotic.lean의 Sorry들

#### Sorry 7: `li_asymptotic`

```lean
theorem li_asymptotic (hRH : RH) (n : ℕ) (hn : n ≥ 1) :
  ∃ E : AsymptoticError,
    (liCoefficient n).re = (n : ℝ)/2 * Real.log n +
                           asymptoticConstant * n +
                           E.bound n := by
  sorry
```

**빈틈 분석**:
- Coffey(2004)의 점근 공식
- ξ 함수의 도함수 표현 필요
- Stirling 근사 필요

**해결 방향**:
1. λₙ을 ξ⁽ⁿ⁾(1/2)로 표현
2. Stirling 공식으로 점근 전개
3. 오차 항 분석

**필요한 Mathlib**:
- `Analysis.SpecialFunctions.Gamma.Stirling`
- `Analysis.Asymptotics.Asymptotics`

**난이도**: ⭐⭐⭐⭐⭐ (매우 높음)

---

#### Sorry 8: `main_term_dominates`

```lean
theorem main_term_dominates (n : ℕ) (hn : n ≥ N₀) :
  (n : ℝ)/2 * Real.log n > errorConstant * Real.sqrt n := by
  sorry
```

**빈틈 분석**:
- n ≥ 10에서 (n/2)log n > 2√n
- 기초적인 부등식 증명

**해결 방향**:
```lean
theorem main_term_dominates (n : ℕ) (hn : n ≥ N₀) :
  (n : ℝ)/2 * Real.log n > errorConstant * Real.sqrt n := by
  -- n = 10 기준으로 시작
  have h10 : (10 : ℝ)/2 * Real.log 10 > 2 * Real.sqrt 10 := by
    norm_num [Real.log_ten, Real.sqrt_ten]
  -- n이 커지면 차이 증가
  sorry
```

**난이도**: ⭐⭐ (낮음, norm_num tactics 활용)

---

### 2.4 Positivity.lean의 Sorry들

#### Sorry 9: `lambda_positive_finite`

```lean
theorem lambda_positive_finite (hRH : RH) :
  ∀ n : ℕ, 1 ≤ n ∧ n < N₀ → (liCoefficient n).re > 0 := by
  ...
  sorry
```

**빈틈 분석**:
- 1 ≤ n ≤ 9에 대한 직접 검증
- Session 09의 수치 결과 활용

**해결 방향**:
1. **Native computation**: Lean4의 `native_decide` 사용
2. **Interval arithmetic**: `Mathlib.Analysis.SpecialFunctions.Pow.NNReal`
3. **외부 증거**: trusted oracle로 수치 결과 입력

**난이도**: ⭐⭐⭐ (중간, 기법에 따라)

---

### 2.5 Main.lean의 Sorry들

#### Sorry 10: `lis_criterion_reverse` (핵심!)

```lean
theorem lis_criterion_reverse :
  (∀ n : ℕ, n ≥ 1 → (liCoefficient n).re > 0) → RH := by
  exact li_positive_implies_rh
```

**빈틈 분석**:
- Li(1997)의 역방향 증명
- off-critical 영점의 폭발 논증

**Li의 원 증명 스케치**:
1. RH 위배 가정: ∃ρ₀: Re(ρ₀) ≠ 1/2
2. |1 - 1/ρ₀| > 1 (off-critical이면)
3. (1 - 1/ρ₀)ⁿ이 지수적으로 폭발
4. 어떤 n에서 λₙ의 실수부가 음수
5. 모순

**형식화 어려움**:
- 폭발 항과 다른 항들의 상호작용
- 무한 합에서의 부호 분석
- 영점의 분포 결과 필요

**난이도**: ⭐⭐⭐⭐⭐ (가장 어려움)

---

## 3. 의존성 그래프

```
            lis_criterion_reverse (핵심!)
                    │
    ┌───────────────┴───────────────┐
    │                               │
li_positive_implies_rh      all_lambda_positive
    │                               │
    │                   ┌───────────┴───────────┐
    │                   │                       │
    │           lambda_positive_large   lambda_positive_finite
    │                   │                       │
    │           li_asymptotic            lambda_computed
    │                   │                       │
    │         ┌─────────┴─────────┐            │
    │         │                   │            │
    │   Coffey(2004)       error_bound    수치 검증
    │         │                   │            │
    └─────────┴───────────────────┴────────────┘
                        │
                 liCoefficient (정의)
                        │
            ┌───────────┴───────────┐
            │                       │
      ZetaZero 구조           무한 합 수렴
```

---

## 4. 우선순위

### 4.1 Critical Path (순서대로)

1. **liCoefficient 정의** - 모든 것의 기반
2. **무한 합 수렴성** - 정의의 well-definedness
3. **li_positive_implies_rh** - 핵심 역방향
4. **li_asymptotic** - 점근 영역 증명

### 4.2 Quick Wins (쉬운 것부터)

1. `one_over_zero_re` - 복소수 산술
2. `one_over_zero_re_pos` - 부등식
3. `main_term_dominates` - 기초 부등식
4. `asymptoticConstant_approx` - 상수 계산

### 4.3 독립적 작업

| 작업 | 의존성 | 담당자 |
|-----|--------|--------|
| 복소수 보조 정리 | 없음 | A |
| 부등식 증명 | 없음 | B |
| 수치 검증 | 없음 | C |
| 영점 이론 | ZetaZero | D |
| 점근 분석 | Coffey | E |

---

## 5. 결론

### 5.1 Sorry 분포

```
█████████████████████████████████████ 완료 (0%)
░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ sorry (100%)

41개 sorry 중 0개 해결
```

### 5.2 핵심 관찰

1. **liCoefficient 정의가 병목**: 이것 없이는 진행 불가
2. **역방향 증명이 가장 어려움**: Li(1997)의 핵심 논증
3. **낮은 난이도 sorry도 존재**: quick wins 가능

### 5.3 현실적 예상

**완전한 형식화까지**:
- liCoefficient 정의: Mathlib 확장 필요
- 보조 정리들: 몇 주의 노력
- 핵심 정리: 수개월 ~ 수년

**부분적 기여**:
- 보조 정리 증명: 즉시 가능
- 구조 개선: 진행 중
- 문서화: 완료

---

**"sorry는 실패가 아니라 도전입니다.
각 sorry는 수학적 질문이며,
모든 질문에 답할 때 RH가 형식화됩니다."**

---

WIA Math Challenge - Session 15
