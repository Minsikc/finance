# 나스닥 선물 및 옵션 데이터 수집기

나스닥 100 선물(NQ=F)의 여러 타임프레임 가격 데이터와 QQQ 옵션 데이터를 자동으로 수집하는 도구입니다.

## 설치 요구사항

```bash
pip install yfinance pandas numpy schedule
```

## 수집되는 데이터

### 가격 데이터 (나스닥 선물 NQ=F)
- **주봉 (1w)**: 5년치 데이터 → `nq_weekly.parquet`
- **일봉 (1d)**: 5년치 데이터 → `nq_daily.parquet`
- **4시간봉 (4h)**: 2년치 데이터 → `nq_4hour.parquet`
- **1시간봉 (1h)**: 2년치 데이터 → `nq_1hour.parquet`
- **15분봉 (15m)**: 60일치 데이터 → `nq_15min.parquet`

### 옵션 데이터 (QQQ 옵션)
- **ATM IV** (At-The-Money Implied Volatility): 내재 변동성
- **Skew**: Put/Call IV 차이 (시장 공포 지표)
- **PCR** (Put-Call Ratio): Put/Call 거래량 비율
- 저장 파일: `nq_option_data.parquet`

## 사용법

### 1. 초기 데이터 다운로드

모든 타임프레임의 과거 데이터와 초기 옵션 데이터를 다운로드합니다.

```bash
# 방법 1: 기본 실행
python datacollector.py

# 방법 2: 명시적 init 모드
python datacollector.py init
```

### 2. 실시간 데이터 업데이트 (1회)

15분봉 가격 데이터와 옵션 데이터를 1회 업데이트합니다.

```bash
python datacollector.py update
```

### 3. 자동 스케줄러 실행 (권장)

15분마다 자동으로 데이터를 업데이트합니다.

#### 방법 A: schedule 라이브러리 사용 (권장)

```bash
python scheduler.py
```

#### 방법 B: 내장 스케줄러 사용

```bash
python datacollector.py schedule
```

### 4. 백그라운드 실행

리눅스/맥에서 백그라운드로 실행:

```bash
# nohup으로 백그라운드 실행
nohup python scheduler.py > scheduler.log 2>&1 &

# 로그 확인
tail -f scheduler.log

# 프로세스 종료
ps aux | grep scheduler.py
kill <PID>
```

## 데이터 구조

### 가격 데이터 컬럼
- `timestamp` (index): 시간
- `open`: 시가
- `high`: 고가
- `low`: 저가
- `close`: 종가
- `volume`: 거래량

### 옵션 데이터 컬럼
- `timestamp` (index): 시간
- `opt_underlying_price`: QQQ 현재가
- `opt_target_expiry`: 옵션 만기일
- `opt_atm_iv`: ATM 내재 변동성
- `opt_skew`: IV Skew (Put - Call)
- `opt_pcr`: Put-Call Ratio

## 데이터 읽기 예제

```python
import pandas as pd

# 15분봉 데이터 읽기
df_15m = pd.read_parquet('data/nq_15min.parquet')
print(df_15m.tail())

# 일봉 데이터 읽기
df_daily = pd.read_parquet('data/nq_daily.parquet')
print(df_daily.tail())

# 옵션 데이터 읽기
df_option = pd.read_parquet('data/nq_option_data.parquet')
print(df_option.tail())

# 15분봉과 옵션 데이터 병합 (시간 기준)
df_merged = df_15m.join(df_option, how='left')
print(df_merged.tail())
```

## 주의사항

1. **yfinance 제한사항**
   - 15분봉은 최대 60일까지만 제공됩니다.
   - 1시간봉/4시간봉은 최대 730일(약 2년)까지 제공됩니다.
   - 일봉/주봉은 최대 5년까지 제공됩니다.

2. **옵션 데이터**
   - 옵션 데이터는 QQQ(나스닥 ETF)를 프록시로 사용합니다.
   - 시장 마감 시간에는 데이터가 정확하지 않을 수 있습니다.
   - 만기일은 7~45일 사이의 옵션을 자동 선택합니다.

3. **데이터 업데이트**
   - 중복 데이터는 자동으로 제거됩니다 (timestamp 기준).
   - 기존 데이터에 새로운 데이터가 추가되는 방식입니다.

4. **시장 시간**
   - 나스닥 선물은 거의 24시간 거래되지만, 유동성은 미국 정규 시장 시간에 가장 높습니다.
   - 옵션 데이터는 미국 시장이 열려있을 때만 업데이트됩니다.

## 파일 구조

```
data/
├── datacollector.py     # 메인 데이터 수집 클래스
├── scheduler.py         # 자동 스케줄러
├── README.md           # 이 파일
├── nq_weekly.parquet   # 주봉 데이터
├── nq_daily.parquet    # 일봉 데이터
├── nq_4hour.parquet    # 4시간봉 데이터
├── nq_1hour.parquet    # 1시간봉 데이터
├── nq_15min.parquet    # 15분봉 데이터
└── nq_option_data.parquet  # 옵션 데이터
```

## 트러블슈팅

### yfinance 설치 오류
```bash
pip install --upgrade yfinance
```

### schedule 라이브러리 없음
```bash
pip install schedule
```

### 데이터가 비어있음
- yfinance API가 일시적으로 응답하지 않을 수 있습니다. 잠시 후 다시 시도하세요.
- 인터넷 연결을 확인하세요.

### 옵션 데이터 오류
- 시장이 열려있는 시간인지 확인하세요.
- QQQ 옵션이 존재하는지 확인하세요 (보통 항상 존재합니다).
