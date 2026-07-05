# 날씨 검색 웹 페이지 실행 방법

이 프로젝트는 Flask 웹 페이지에서 위치를 입력받고, Open-Meteo API로 오늘의 시간별 날씨를 불러온 뒤 Matplotlib 그래프로 시각화합니다.

## 1. 필요한 패키지 확인

Python 3이 필요합니다. Flask와 Matplotlib이 설치되어 있어야 합니다.

```bash
python3 -c "import flask, matplotlib; print('ok')"
```

패키지가 없다면 설치합니다.

```bash
python3 -m pip install flask matplotlib
```

## 2. 웹 서버 실행

프로젝트 폴더에서 아래 명령을 실행합니다.

```bash
python3 app.py
```

정상 실행되면 다음 주소로 접속합니다.

```text
http://127.0.0.1:5001
```

## 3. 사용 방법

1. 웹 페이지의 위치 입력칸에 `서울`, `부산`, `Tokyo`, `New York` 같은 위치를 입력합니다.
2. `검색` 버튼을 누릅니다.
3. 오늘의 시간별 기온 그래프와 날씨 상세 표가 표시됩니다.

그래프는 서버리스 배포 환경에 맞춰 파일로 저장하지 않고, 요청마다 메모리에서 생성되어 웹 페이지에 바로 표시됩니다.

## 4. 서버 종료

터미널에서 `Ctrl + C`를 누르면 Flask 개발 서버가 종료됩니다.

## 5. 참고

- 날씨 데이터는 Open-Meteo Forecast API를 사용합니다.
- 위치 검색은 Open-Meteo Geocoding API를 사용합니다.
- 인터넷 연결이 필요합니다.
- 기본 서버 포트는 `5001`입니다.

## 6. Vercel 배포

이 프로젝트는 Vercel Python Runtime에서 Flask 앱으로 배포할 수 있도록 설정되어 있습니다.

배포 관련 파일은 다음과 같습니다.

- `requirements.txt`: Vercel이 설치할 Python 패키지 목록
- `.python-version`: Vercel에서 사용할 Python 버전
- `vercel.json`: Python 함수 실행 옵션
- `.vercelignore`: 배포에 필요 없는 로컬 캐시와 생성 파일 제외

Vercel CLI를 사용한다면 아래 순서로 배포합니다.

```bash
npm i -g vercel
vercel
```

로컬에서 Vercel 환경과 비슷하게 실행하려면 아래 명령을 사용할 수 있습니다.

```bash
vercel dev
```

이 경우 기본 접속 주소는 보통 다음과 같습니다.

```text
http://localhost:3000
```

GitHub 저장소를 Vercel에 연결해서 배포하는 경우에는 프로젝트 루트에 있는 `app.py`의 `app` 변수를 Vercel이 Flask 엔트리포인트로 인식합니다.
