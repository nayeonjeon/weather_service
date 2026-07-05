# Open-Meteo Weather Web

Flask 기반의 날씨 검색 웹 페이지입니다. 사용자가 위치를 입력하면 Open-Meteo API로 오늘의 시간별 날씨를 불러오고, Matplotlib으로 기온 그래프를 생성해 웹 페이지에 표시합니다.

## 주요 기능

- 위치명 검색
- 오늘 시간별 기온 그래프 표시
- 습도, 강수확률, 강수량, 풍속, 날씨 상태 표 제공
- Vercel Python Runtime 배포 설정 포함

## 로컬 실행

```bash
python3 -m pip install -r requirements.txt
python3 app.py
```

브라우저에서 접속합니다.

```text
http://127.0.0.1:5001
```

## Vercel 배포

Vercel CLI를 사용할 경우:

```bash
npm i -g vercel
vercel
```

자세한 실행 및 배포 방법은 [RUN_WEB_APP.md](RUN_WEB_APP.md)를 참고하세요.
