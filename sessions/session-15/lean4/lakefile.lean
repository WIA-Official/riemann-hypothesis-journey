/-
  RiemannHypothesis - Lean4 Formalization of Li's Criterion
  Session 15: 리만 가설의 형식 증명 시도

  이 프로젝트는 Li's Criterion을 Lean4로 형식화합니다:
  RH ⟺ ∀n≥1, λₙ > 0
-/

import Lake
open Lake DSL

package RiemannHypothesis where
  version := v!"0.1.0"
  keywords := #["mathematics", "number-theory", "riemann-hypothesis"]
  description := "Lean4 formalization of Li's Criterion for the Riemann Hypothesis"

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.14.0"

@[default_target]
lean_lib RiemannHypothesis where
  globs := #[.submodules `RiemannHypothesis]
  -- 소스 파일 위치
  srcDir := "."
