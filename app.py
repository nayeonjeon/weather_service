#!/usr/bin/env python3
"""Weather search web app powered by Open-Meteo."""

from __future__ import annotations

import json
import os
import tempfile
from base64 import b64encode
from io import BytesIO
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import urlopen

os.environ.setdefault(
    "MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "matplotlib-cache")
)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from flask import Flask, render_template, request

from open_meteo_hourly_today import (
    WEATHER_CODES,
    fetch_today_hourly,
    get_today_temperature_series,
)


os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)

app = Flask(__name__)


LOCATION_ALIASES = {
    "서울": "Seoul",
    "부산": "Busan",
    "대구": "Daegu",
    "인천": "Incheon",
    "광주": "Gwangju",
    "대전": "Daejeon",
    "울산": "Ulsan",
    "세종": "Sejong",
    "제주": "Jeju",
    "수원": "Suwon",
    "춘천": "Chuncheon",
    "강릉": "Gangneung",
    "청주": "Cheongju",
    "전주": "Jeonju",
    "목포": "Mokpo",
    "포항": "Pohang",
}


def geocode_location(query: str) -> dict | None:
    search_name = LOCATION_ALIASES.get(query, query)
    params = {
        "name": search_name,
        "count": 1,
        "language": "ko" if search_name == query else "en",
        "format": "json",
    }
    url = f"https://geocoding-api.open-meteo.com/v1/search?{urlencode(params)}"

    with urlopen(url, timeout=10) as response:
        payload = json.load(response)

    results = payload.get("results", [])
    return results[0] if results else None


def location_label(location: dict) -> str:
    parts = [
        location.get("name"),
        location.get("admin1"),
        location.get("country"),
    ]
    return ", ".join(part for part in parts if part)


def build_temperature_chart_data_uri(data: dict, label: str) -> str:
    today, times, temperatures, unit = get_today_temperature_series(data)
    if not times:
        raise ValueError("오늘의 시간별 기온 데이터가 없습니다.")

    x_values = list(range(len(times)))

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.plot(x_values, temperatures, marker="o", linewidth=2.5, color="#1d4ed8")
    ax.fill_between(
        x_values, temperatures, min(temperatures), color="#93c5fd", alpha=0.35
    )
    ax.set_title(f"{label} hourly temperature - {today}", fontsize=15, pad=14)
    ax.set_xlabel("Time")
    ax.set_ylabel(f"Temperature ({unit})")
    ax.set_xticks(x_values)
    ax.set_xticklabels(times)
    ax.grid(True, linestyle="--", alpha=0.3)
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()

    buffer = BytesIO()
    fig.savefig(buffer, format="png", dpi=150)
    plt.close(fig)
    buffer.seek(0)

    encoded = b64encode(buffer.read()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def build_hourly_rows(data: dict) -> list[dict]:
    hourly = data["hourly"]
    units = data.get("hourly_units", {})
    today = hourly["time"][0][:10]
    rows = []

    for index, timestamp in enumerate(hourly["time"]):
        if not timestamp.startswith(today):
            continue

        weather_code = hourly["weather_code"][index]
        rows.append(
            {
                "time": timestamp[11:16],
                "temperature": f"{hourly['temperature_2m'][index]}{units.get('temperature_2m', '')}",
                "humidity": f"{hourly['relative_humidity_2m'][index]}{units.get('relative_humidity_2m', '')}",
                "precipitation_probability": (
                    f"{hourly['precipitation_probability'][index]}"
                    f"{units.get('precipitation_probability', '')}"
                ),
                "precipitation": f"{hourly['precipitation'][index]}{units.get('precipitation', '')}",
                "wind_speed": f"{hourly['wind_speed_10m'][index]}{units.get('wind_speed_10m', '')}",
                "weather": WEATHER_CODES.get(weather_code, f"Code {weather_code}"),
            }
        )

    return rows


def weather_summary(data: dict) -> dict:
    today, _, temperatures, unit = get_today_temperature_series(data)
    if not temperatures:
        return {"date": today, "unit": unit}

    return {
        "date": today,
        "unit": unit,
        "min": min(temperatures),
        "max": max(temperatures),
        "average": round(sum(temperatures) / len(temperatures), 1),
    }


@app.route("/", methods=["GET", "POST"])
def index():
    query = request.form.get("location", "").strip()
    context = {"query": query}

    if request.method == "POST":
        if not query:
            context["error"] = "위치를 입력해주세요."
            return render_template("index.html", **context)

        try:
            location = geocode_location(query)
            if not location:
                context["error"] = f"'{query}' 위치를 찾지 못했습니다."
                return render_template("index.html", **context)

            label = location_label(location)
            data = fetch_today_hourly(
                location["latitude"],
                location["longitude"],
                location.get("timezone") or "auto",
            )
            chart_data_uri = build_temperature_chart_data_uri(data, label)
            context.update(
                {
                    "location": label,
                    "latitude": location["latitude"],
                    "longitude": location["longitude"],
                    "timezone": data.get("timezone", location.get("timezone")),
                    "chart_data_uri": chart_data_uri,
                    "summary": weather_summary(data),
                    "rows": build_hourly_rows(data),
                    "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
            )
        except Exception as exc:
            context["error"] = f"날씨를 불러오지 못했습니다: {exc}"

    return render_template("index.html", **context)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
