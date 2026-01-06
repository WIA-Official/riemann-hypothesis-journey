/-
  RiemannHypothesis.lean
  루트 모듈 - 모든 하위 모듈을 임포트

  Session 15: 리만 가설 형식화
  작성일: 2026-01-05
-/

import RiemannHypothesis.Basic
import RiemannHypothesis.Lambda1
import RiemannHypothesis.Asymptotic
import RiemannHypothesis.Positivity
import RiemannHypothesis.Main

/-!
# Riemann Hypothesis - Lean4 Formalization

이 프로젝트는 Li's Criterion을 통해 리만 가설을 형식화합니다.

## 개요

**Li's Criterion (1997):**
$$\text{RH} \iff \forall n \geq 1: \lambda_n > 0$$

여기서 $\lambda_n$은 Li 계수:
$$\lambda_n = \sum_{\rho} \left[1 - \left(1 - \frac{1}{\rho}\right)^n\right]$$

## 모듈 구조

- `Basic.lean`: 기본 정의 (ZetaZero, liCoefficient, RH)
- `Lambda1.lean`: λ₁ > 0 증명 (RH 독립!)
- `Asymptotic.lean`: 점근 공식 (Coffey 2004)
- `Positivity.lean`: 양수성 정리들
- `Main.lean`: 최종 정리

## 주요 정리

```lean
-- Li's Criterion
theorem lis_criterion_full :
  RH ↔ ∀ n : ℕ, n ≥ 1 → (liCoefficient n).re > 0

-- 조건부 RH 증명
theorem riemann_hypothesis_conditional
  (hLi : ∀ n : ℕ, n ≥ 1 → (liCoefficient n).re > 0) : RH
```

## 빌드 방법

```bash
lake update
lake build
```

## 현재 상태

이 프로젝트는 **증명 스켈레톤**입니다.
`sorry`로 표시된 부분들이 아직 형식화되지 않았습니다.

완전한 형식 증명을 위해서는:
1. 무한 합의 수렴성 증명
2. Li(1997) 역방향 증명의 형식화
3. Coffey(2004) 점근 공식의 형식화
4. 유한 영역의 수치 검증 형식화

## 참고문헌

1. Li, X.-J. (1997). "The positivity of a sequence of numbers and the Riemann hypothesis"
2. Coffey, M.W. (2004). "Relations and positivity results for derivatives of the Riemann ξ function"
3. Bombieri, E. & Lagarias, J.C. (1999). "Complements to Li's criterion for the Riemann hypothesis"

---

WIA Math Challenge - Session 15
2026-01-05
-/
