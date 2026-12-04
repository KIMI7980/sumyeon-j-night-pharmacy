# 심야 약국을 어느 구에 열까? (J팀)

서울 25개 자치구의 심야 영업 약국 수를 인구(전체·65세 이상·9세 이하)와 비교해,
심야 약국을 우선 늘려야 할 구를 찾는 서비스입니다.

- 팀원: 김희원, 이가영, 유태정
- 데이터 기준: 약국 2026-11-19 21:58 수집 (5,471행 → 정리 후 5,462행), 인구 2026년 10월

## 사용 데이터
| 데이터 | 출처 | 방식 |
| --- | --- | --- |
| 약국 정보 | 국립중앙의료원_전국 약국 정보 조회 서비스 (공공데이터포털) | 공공 API, 인증키 필요 |
| 연령별 인구 | 행정안전부 주민등록 인구통계 | CSV |

## 폴더 구조
```
src/            수집·정리 코드 (collect.py, clean.py)
data/raw/       기준 원본 데이터
data/processed/ clean.py 실행 결과 (저장소에는 올리지 않음)
data/sample/    기준 CSV가 없을 때 쓰는 샘플
reports/        건수 검증표
docs/           요구사항 정의서, AI 작업 기록
app/            API 서버(server.py), Streamlit 화면(dashboard.py)
streamlit_app.py 공개 배포용 화면 (정리된 CSV 직접 조회)
data/deploy/    공개 배포용 정리된 약국·인구 데이터
```

- [요구사항 정의서](docs/requirements.md)
- [건수 검증표](reports/count_check.md) 및 `reports/`의 상세 검증표
- [AI 프롬프트와 확인 기록](docs/prompts.md)
- [공개 서비스](https://sumyeon-j-night-pharmacy.streamlit.app/)

## 설치

Git과 Python 3.11이 설치된 상태에서 첫 번째 터미널을 엽니다. Windows에서는 Git Bash를 사용합니다.

```bash
git clone https://github.com/KIMI7980/sumyeon-j-night-pharmacy.git
cd sumyeon-j-night-pharmacy
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

팀원용 개발 폴더를 받았다면 `git clone` 대신 받은 폴더로 이동하고 `python -m venv .venv`부터 실행합니다. macOS·Linux에서는 두 터미널 모두 `source .venv/bin/activate`를 사용합니다.

## 서버 실행

첫 번째 터미널에서 설치를 마친 뒤 같은 프로젝트 폴더에서 실행합니다.

```bash
python -m uvicorn app.server:app
```

서버가 시작되면 [API 테스트 화면](http://127.0.0.1:8000/docs)에서 `GET /api/night-pharmacies`를 실행할 수 있습니다.

## 화면 실행

서버용 터미널을 켜 둔 채 두 번째 터미널을 엽니다. 아래 `cd`는 두 번째 터미널을 저장소의 상위 폴더에서 열었을 때의 예입니다.

```bash
cd sumyeon-j-night-pharmacy
source .venv/Scripts/activate
python -m streamlit run app/dashboard.py
```

브라우저에서 [Streamlit 화면](http://localhost:8501)을 엽니다.
기준 CSV가 있는 상태에서 기본 조건(월요일 22시, 전체 자치구, 전체 인구)으로 조회하면 약국 208곳과 서울 인구 10만 명당 2.24곳이 표시됩니다.
종료할 때는 화면용 터미널에서 `Ctrl + C`를 누른 뒤 서버용 터미널에서도 `Ctrl + C`를 누릅니다.

## 공개 배포 화면

공개 배포 화면은 별도 API 서버 없이 정리된 CSV를 읽습니다. 같은 화면을 로컬에서 확인하려면 프로젝트 폴더에서 실행합니다.

```bash
python -m streamlit run streamlit_app.py
```

Streamlit Community Cloud에서 저장소 `KIMI7980/sumyeon-j-night-pharmacy`, 브랜치 `main`, 파일 `streamlit_app.py`를 선택합니다. Python 버전은 3.11로 설정합니다. 배포 데이터는 약국 2026-11-19, 인구 2026년 10월 기준입니다.

## 인증키 없이 샘플 실행

`data/raw/`의 약국·인구 기준 CSV가 모두 있으면 인증키 없이 기준 데이터로 실행됩니다. 아래는 프로젝트 폴더에서 기준 약국 CSV의 이름을 잠시 바꿔 샘플 전환을 확인하는 순서입니다.

1. 두 터미널에서 실행 중인 화면과 서버를 `Ctrl + C`로 종료합니다. 서버용 터미널에서 기준 약국 CSV의 이름을 바꾸고 서버를 시작합니다.

   ```bash
   mv data/raw/pharmacy_seoul_raw.csv data/raw/pharmacy_seoul_raw.csv.bak
   python -m uvicorn app.server:app
   ```

   PowerShell에서는 첫 줄 대신 `Rename-Item -LiteralPath data/raw/pharmacy_seoul_raw.csv -NewName pharmacy_seoul_raw.csv.bak`를 실행합니다.

2. [API 테스트 화면](http://127.0.0.1:8000/docs)에서 `GET /api/night-pharmacies`의 **Try it out → Execute**를 누릅니다. 응답의 `"is_sample": true`를 확인합니다. 두 번째 터미널에서 화면을 실행하면 샘플 안내가 표시됩니다.
3. 확인을 마치면 화면과 서버를 `Ctrl + C`로 종료합니다. 서버용 터미널에서 원래 파일명으로 되돌린 뒤 다시 시작합니다.

   ```bash
   mv data/raw/pharmacy_seoul_raw.csv.bak data/raw/pharmacy_seoul_raw.csv
   python -m uvicorn app.server:app
   ```

   PowerShell에서는 첫 줄 대신 `Rename-Item -LiteralPath data/raw/pharmacy_seoul_raw.csv.bak -NewName pharmacy_seoul_raw.csv`를 실행합니다. 같은 API 요청에서 `"is_sample": false`가 나오면 기준 데이터로 돌아온 것입니다.

## 기준 건수 검증

`python src/clean.py`를 실행하면 정리 후 5,462곳, 월요일 22시 208곳, 월요일 24시 46곳이 출력됩니다.

## 인증키 (선택)
데이터를 새로 수집할 때만 필요합니다. 인증키가 없어도 위 실행은 그대로 됩니다.
1. 공공데이터포털에서 "국립중앙의료원_전국 약국 정보 조회 서비스" 활용신청
2. `.env.example`을 복사해 `.env`를 만들고 `PHARMACY_API_KEY=`에 키 입력
3. `python src/collect.py`

새로 수집한 약국 데이터는 `data/raw/pharmacy_seoul_raw_YYYYMMDD_HHMMSS.csv`에 저장됩니다.
서버와 건수 검증은 기존 `data/raw/pharmacy_seoul_raw.csv`(2026-11-19 기준 파일)를 사용합니다.

`.env`는 GitHub에 올리지 않습니다.
