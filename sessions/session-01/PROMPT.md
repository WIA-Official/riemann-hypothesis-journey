# Session 01: 영점 직접 계산 (Zero Computation)

## 🎯 목표
리만 제타 함수의 비자명 영점을 대규모로 계산하고, 모든 영점이 임계선 Re(s) = 1/2 위에 있는지 검증

---

## 📋 미션

### Phase 1: 워밍업 (Python)
1. mpmath 라이브러리로 첫 1,000개 영점 계산
2. 각 영점의 실수부가 정확히 0.5인지 검증
3. 영점 데이터 저장 (JSON)

### Phase 2: 확장 (Python)
1. 10,000개 영점 계산
2. 100,000개 영점 계산 (시간 측정)
3. 계산 정밀도별 비교 (15자리, 25자리, 50자리)

### Phase 3: 고성능 (Rust)
1. 100만개 영점 계산
2. 병렬 처리 구현
3. 1조 범위 검증 (콜라츠처럼 샘플링)

---

## 🔧 핵심 코드

### Python (mpmath)
```python
from mpmath import mp, zetazero, zeta

# 정밀도 설정
mp.dps = 50  # 50자리 정밀도

# n번째 영점 계산
def compute_zero(n):
    """n번째 비자명 영점 계산"""
    zero = zetazero(n)
    return {
        'n': n,
        'real': float(zero.real),
        'imag': float(zero.imag),
        'on_critical_line': abs(zero.real - 0.5) < 1e-30
    }

# 첫 1000개 영점
zeros = [compute_zero(n) for n in range(1, 1001)]

# 임계선 검증
off_line = [z for z in zeros if not z['on_critical_line']]
print(f"임계선 밖 영점: {len(off_line)}")  # 0이어야 함
```

### 검증 포인트
```python
# 첫 번째 영점 확인
zetazero(1)  # 예상: 0.5 + 14.134725141734693790457251983562j

# 제타 함수에 영점 대입 → 0인지 확인
s = zetazero(1)
print(abs(zeta(s)))  # 예상: 0에 매우 가까움 (< 1e-30)
```

---

## 📊 예상 결과

| 범위 | 영점 수 | 예상 시간 | 임계선 밖 |
|------|---------|----------|----------|
| 1-1,000 | 1,000 | ~1분 | 0 |
| 1-10,000 | 10,000 | ~10분 | 0 |
| 1-100,000 | 100,000 | ~2시간 | 0 |
| 1-1,000,000 | 1,000,000 | Rust 필요 | 0 |

---

## 📁 출력 파일

```
session-01/
├── PROMPT.md           ← 이 파일
├── compute_zeros.py    ← Python 계산 코드
├── verify_zeros.py     ← 검증 코드
├── results/
│   ├── zeros_1k.json   ← 첫 1,000개 영점
│   ├── zeros_10k.json  ← 10,000개 영점
│   └── stats.json      ← 통계
└── REPORT.md           ← 결과 보고서
```

---

## ✅ 성공 기준

1. [ ] 계산된 모든 영점의 Re(s) = 0.5 (오차 < 1e-30)
2. [ ] ζ(s) = 0 검증 (|ζ(s)| < 1e-30)
3. [ ] 임계선 밖 영점 = 0
4. [ ] 최소 10,000개 영점 계산 완료

---

## 🔗 다음 세션 연결

계산된 영점 데이터 → Session 02 (분포 패턴), Session 03 (간격 통계)
