"""
나스닥 선물 및 옵션 데이터 자동 수집 스케줄러

이 스크립트는 schedule 라이브러리를 사용하여 15분마다 데이터를 자동으로 수집합니다.
"""

import schedule
import time
from datetime import datetime
from datacollector import NasdaqDataCollector


def update_job():
    """15분마다 실행될 작업"""
    print("\n" + "="*70)
    print(f"스케줄된 업데이트 실행 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")
    print("="*70)

    collector = NasdaqDataCollector(save_dir='data')

    try:
        # 15분봉 가격 데이터 및 옵션 데이터 업데이트
        collector.update_all_realtime_data()
        print(f"\n업데이트 완료 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}]")

    except Exception as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()


def main():
    """메인 스케줄러"""
    print("="*70)
    print("나스닥 선물/옵션 데이터 자동 수집 스케줄러 시작")
    print("="*70)
    print(f"시작 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("수집 주기: 15분마다")
    print("종료: Ctrl+C")
    print("="*70)

    # 즉시 한 번 실행
    print("\n초기 데이터 수집 실행 중...")
    update_job()

    # 15분마다 실행되도록 스케줄 설정
    schedule.every(15).minutes.do(update_job)

    # 무한 루프로 스케줄 실행
    print("\n스케줄러가 실행 중입니다. 다음 업데이트를 기다리는 중...")

    while True:
        try:
            schedule.run_pending()
            time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n스케줄러 종료됨")
            break
        except Exception as e:
            print(f"\n스케줄러 오류: {e}")
            print("계속 실행합니다...")
            time.sleep(60)


if __name__ == "__main__":
    main()
