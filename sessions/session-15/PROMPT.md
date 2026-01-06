# Session 15: Lean4 형식 증명 - Li's Criterion

## 미션
Li's Criterion을 Lean4로 형식화
- 각 단계를 기계가 검증
- 빈틈이 있으면 컴파일 안 됨
- "증명된 증명" 달성

## 왜 Lean4인가?

### 수학 증명의 문제
- 인간은 실수함
- Shimizu 논문: 빈틈 5개 발견
- 우리 Session들: 순환 논증 발견

### Lean4 장점
- 모든 단계 기계 검증
- 빈틈 있으면 컴파일 에러
- Mathlib: 방대한 수학 라이브러리
- 리만 ζ 함수 이미 정의됨!

## 목표

1. Lean4 프로젝트 설정
2. Li's Criterion 형식화
3. sorry 분석으로 빈틈 식별
4. 가능한 많은 sorry 해결

## 성공 기준

1. 모든 .lean 파일 컴파일 성공
2. sorry 0개 (이상적)
3. `theorem riemann_hypothesis` 증명 완료

## 참고 자료

- Mathlib ZetaFunction
- Lean4 Tutorial
- Li (1997) 원 논문
- Coffey (2004) 점근 공식
