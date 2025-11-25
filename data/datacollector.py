import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

class NasdaqDataCollector:
    def __init__(self, save_dir='data'):
        self.futures_ticker = "NQ=F"  # 나스닥 100 선물
        self.option_proxy_ticker = "QQQ"  # 옵션 지표용 Proxy (나스닥 ETF)
        self.save_dir = save_dir

        # 타임프레임 설정: (interval, period, 파일명)
        self.timeframes = {
            '1w': ('1wk', '5y', 'nq_weekly.parquet'),
            '1d': ('1d', '5y', 'nq_daily.parquet'),
            '4h': ('1h', '730d', 'nq_4hour.parquet'),  # 4시간봉은 1시간 데이터를 리샘플링
            '1h': ('1h', '730d', 'nq_1hour.parquet'),
            '15m': ('15m', '60d', 'nq_15min.parquet')
        }

        # 옵션 데이터 파일명
        self.option_data_file = 'nq_option_data.parquet'

        # 저장 디렉토리 생성
        os.makedirs(save_dir, exist_ok=True)

    def get_futures_price_history(self, period="5y", interval="1d"):
        """
        나스닥 선물의 OHLCV 데이터를 가져옵니다.
        """
        print(f"[Price] Fetching {self.futures_ticker} data (interval={interval}, period={period})...")
        try:
            # 야후 파이낸스에서 데이터 다운로드
            df = yf.download(self.futures_ticker, period=period, interval=interval, progress=False, auto_adjust=False)

            # 데이터가 비어있는지 확인
            if df.empty:
                print(f"No data available for interval={interval}, period={period}")
                return pd.DataFrame()

            # 멀티 인덱스 컬럼 정리 (yfinance 버전에 따라 다를 수 있음)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.droplevel(1)

            # 컬럼 소문자 변환 및 정리
            df.rename(columns={
                'Open': 'open', 'High': 'high', 'Low': 'low',
                'Close': 'close', 'Volume': 'volume'
            }, inplace=True)

            # 필요한 컬럼만 선택
            df = df[['open', 'high', 'low', 'close', 'volume']]
            df.index.name = 'timestamp'

            # 시간대 제거 (UTC 기준 통일) 혹은 로컬로 변환
            if df.index.tz is not None:
                df.index = df.index.tz_convert(None)

            print(f"  Downloaded {len(df)} rows from {df.index[0]} to {df.index[-1]}")
            return df
        except Exception as e:
            print(f"Error fetching futures price: {e}")
            return pd.DataFrame()

    def resample_to_4hour(self, df):
        """
        1시간봉 데이터를 4시간봉으로 리샘플링합니다.
        """
        if df.empty:
            return pd.DataFrame()

        resampled = df.resample('4H').agg({
            'open': 'first',
            'high': 'max',
            'low': 'min',
            'close': 'last',
            'volume': 'sum'
        }).dropna()

        return resampled

    def get_option_metrics_snapshot(self):
        """
        QQQ 옵션 체인을 조회하여 현재 시점의 시장 심리(IV, Skew, PCR)를 계산합니다.
        주의: 이것은 '현재 시점'의 스냅샷입니다.
        """
        print(f"[Option] Fetching {self.option_proxy_ticker} option chain...")
        try:
            qqq = yf.Ticker(self.option_proxy_ticker)
            
            # 1. 현재 주가 가져오기 (ATM 기준점)
            current_price = qqq.history(period='1d')['Close'].iloc[-1]
            
            # 2. 만기일 선정 (가장 가까운 월물 혹은 위클리)
            # 너무 짧은 만기(0일)는 노이즈가 심하므로 7일~30일 사이 만기 선택 추천
            expirations = qqq.options
            target_date = None
            for exp in expirations:
                days_to_exp = (datetime.strptime(exp, '%Y-%m-%d') - datetime.now()).days
                if 7 <= days_to_exp <= 45: # 1주 ~ 1달 반 사이
                    target_date = exp
                    break
            
            if target_date is None:
                target_date = expirations[0] # 없으면 가장 빠른거

            # 3. 옵션 체인 다운로드
            opt = qqq.option_chain(target_date)
            calls = opt.calls
            puts = opt.puts
            
            # 4. 파생 지표 계산
            
            # (A) ATM IV (내재변동성)
            # 현가와 행사가 차이가 가장 적은 옵션 찾기
            atm_call = calls.iloc[(calls['strike'] - current_price).abs().argsort()[:1]]
            atm_put = puts.iloc[(puts['strike'] - current_price).abs().argsort()[:1]]
            
            # impliedVolatility 컬럼 사용 (없으면 계산해야 함)
            avg_iv = (atm_call['impliedVolatility'].values[0] + atm_put['impliedVolatility'].values[0]) / 2
            
            # (B) SKEW (Put IV - Call IV at 5% OTM)
            # 하락(Put)에 대한 공포가 상승(Call)보다 얼마나 비싼가
            strike_put_otm = current_price * 0.95
            strike_call_otm = current_price * 1.05
            
            put_otm = puts.iloc[(puts['strike'] - strike_put_otm).abs().argsort()[:1]]
            call_otm = calls.iloc[(calls['strike'] - strike_call_otm).abs().argsort()[:1]]
            
            skew = put_otm['impliedVolatility'].values[0] - call_otm['impliedVolatility'].values[0]
            
            # (C) PCR (Put Call Ratio - Volume)
            total_put_vol = puts['volume'].sum()
            total_call_vol = calls['volume'].sum()
            pcr = total_put_vol / total_call_vol if total_call_vol > 0 else 0
            
            snapshot = {
                'timestamp': datetime.now().replace(second=0, microsecond=0),
                'opt_underlying_price': current_price,
                'opt_target_expiry': target_date,
                'opt_atm_iv': avg_iv,
                'opt_skew': skew,
                'opt_pcr': pcr
            }
            return pd.DataFrame([snapshot]).set_index('timestamp')
            
        except Exception as e:
            print(f"Error fetching option metrics: {e}")
            return pd.DataFrame()

    def download_all_timeframes(self):
        """
        모든 타임프레임의 데이터를 다운로드하고 개별 파일로 저장합니다.
        """
        print("=" * 60)
        print("나스닥 선물 데이터 다운로드 시작")
        print("=" * 60)

        for tf_name, (interval, period, filename) in self.timeframes.items():
            print(f"\n[{tf_name}] 다운로드 중...")

            # 데이터 다운로드
            if tf_name == '4h':
                # 4시간봉은 1시간 데이터를 리샘플링
                df_1h = self.get_futures_price_history(period=period, interval='1h')
                df = self.resample_to_4hour(df_1h)
            else:
                df = self.get_futures_price_history(period=period, interval=interval)

            # 데이터가 있으면 저장
            if not df.empty:
                filepath = os.path.join(self.save_dir, filename)
                df.to_parquet(filepath)
                print(f"  저장 완료: {filepath}")
                print(f"  데이터 형태: {df.shape}")
                print(f"  기간: {df.index[0]} ~ {df.index[-1]}")
                print(f"  샘플 데이터:\n{df.head(3)}")
            else:
                print(f"  경고: {tf_name} 데이터를 가져올 수 없습니다.")

        print("\n" + "=" * 60)
        print("모든 타임프레임 다운로드 완료")
        print("=" * 60)

    def download_initial_option_data(self):
        """
        초기 옵션 데이터를 다운로드합니다.
        """
        print("\n" + "=" * 60)
        print("옵션 데이터 초기 다운로드 시작")
        print("=" * 60)

        df_option = self.get_option_metrics_snapshot()

        if not df_option.empty:
            filepath = os.path.join(self.save_dir, self.option_data_file)
            df_option.to_parquet(filepath)
            print(f"  저장 완료: {filepath}")
            print(f"  데이터 형태: {df_option.shape}")
            print(f"  샘플 데이터:\n{df_option}")
        else:
            print("  경고: 옵션 데이터를 가져올 수 없습니다.")

        print("=" * 60)

    def update_option_data(self):
        """
        15분마다 실행하여 옵션 데이터를 업데이트합니다.
        """
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 옵션 데이터 업데이트 시작...")

        # 현재 옵션 지표 가져오기
        df_option = self.get_option_metrics_snapshot()

        if not df_option.empty:
            filepath = os.path.join(self.save_dir, self.option_data_file)

            # 기존 파일이 있으면 로드해서 붙이기
            if os.path.exists(filepath):
                try:
                    existing_df = pd.read_parquet(filepath)
                    # 중복 제거 후 병합
                    combined_df = pd.concat([existing_df, df_option])
                    combined_df = combined_df[~combined_df.index.duplicated(keep='last')]
                    combined_df.sort_index(inplace=True)
                except Exception as e:
                    print(f"  기존 데이터 로드 실패: {e}")
                    combined_df = df_option
            else:
                combined_df = df_option

            # 저장
            combined_df.to_parquet(filepath)
            print(f"  [Success] 옵션 데이터 업데이트 완료")
            print(f"  총 데이터 수: {len(combined_df)} rows")
            print(f"  최신 데이터:\n{combined_df.tail(1)}")
        else:
            print("  [Fail] 옵션 데이터를 가져올 수 없습니다.")

    def update_15min_price_data(self):
        """
        15분마다 실행하여 15분봉 가격 데이터를 업데이트합니다.
        """
        print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 15분봉 가격 데이터 업데이트 시작...")

        # 최근 1일치 15분봉 데이터 가져오기
        df_price = self.get_futures_price_history(period='1d', interval='15m')

        if not df_price.empty:
            filepath = os.path.join(self.save_dir, 'nq_15min.parquet')

            # 기존 파일이 있으면 로드해서 붙이기
            if os.path.exists(filepath):
                try:
                    existing_df = pd.read_parquet(filepath)
                    # 중복 제거 후 병합
                    combined_df = pd.concat([existing_df, df_price])
                    combined_df = combined_df[~combined_df.index.duplicated(keep='last')]
                    combined_df.sort_index(inplace=True)
                except Exception as e:
                    print(f"  기존 데이터 로드 실패: {e}")
                    combined_df = df_price
            else:
                combined_df = df_price

            # 저장
            combined_df.to_parquet(filepath)
            print(f"  [Success] 15분봉 데이터 업데이트 완료")
            print(f"  총 데이터 수: {len(combined_df)} rows")
            print(f"  최신 데이터:\n{combined_df.tail(1)}")
        else:
            print("  [Fail] 15분봉 데이터를 가져올 수 없습니다.")

    def update_all_realtime_data(self):
        """
        15분마다 실행하여 가격 데이터와 옵션 데이터를 모두 업데이트합니다.
        """
        print("\n" + "=" * 60)
        print(f"실시간 데이터 업데이트 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
        print("=" * 60)

        # 15분봉 가격 데이터 업데이트
        self.update_15min_price_data()

        # 옵션 데이터 업데이트
        self.update_option_data()

        print("=" * 60)

# ---------------------------------------------------------
# 실행 코드
# ---------------------------------------------------------
if __name__ == "__main__":
    import sys

    # 데이터 수집기 초기화
    collector = NasdaqDataCollector(save_dir='data')

    # 명령행 인자에 따라 다른 동작 수행
    if len(sys.argv) > 1:
        mode = sys.argv[1]

        if mode == 'init':
            # 초기 데이터 다운로드
            print("초기 데이터 다운로드 모드")
            collector.download_all_timeframes()
            collector.download_initial_option_data()

        elif mode == 'update':
            # 실시간 업데이트 (15분봉 + 옵션)
            print("실시간 데이터 업데이트 모드")
            collector.update_all_realtime_data()

        elif mode == 'schedule':
            # 스케줄러 모드 (15분마다 자동 업데이트)
            import time
            print("스케줄러 모드 시작 - 15분마다 자동 업데이트")
            print("종료하려면 Ctrl+C를 누르세요.\n")

            while True:
                try:
                    collector.update_all_realtime_data()

                    # 다음 실행까지 15분 대기
                    print(f"\n다음 업데이트까지 15분 대기 중...")
                    time.sleep(15 * 60)  # 15분 = 900초

                except KeyboardInterrupt:
                    print("\n\n스케줄러 종료됨")
                    break
                except Exception as e:
                    print(f"\n오류 발생: {e}")
                    print("5분 후 재시도...")
                    time.sleep(5 * 60)

        else:
            print("알 수 없는 모드입니다.")
            print("사용법:")
            print("  python datacollector.py init      # 초기 데이터 다운로드")
            print("  python datacollector.py update    # 실시간 데이터 업데이트 (1회)")
            print("  python datacollector.py schedule  # 15분마다 자동 업데이트")

    else:
        # 기본 동작: 초기 데이터 다운로드
        print("기본 모드: 초기 데이터 다운로드")
        collector.download_all_timeframes()
        collector.download_initial_option_data()