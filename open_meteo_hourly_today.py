#!/usr/bin/env python3
"""Fetch today's hourly weather forecast from the Open-Meteo API."""

from __future__ import annotations

import argparse
import json
import os
from datetime import date
from urllib.parse import urlencode
from urllib.request import urlopen


WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def fetch_today_hourly(latitude: float, longitude: float, timezone: str) -> dict:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": ",".join(
            [
                "temperature_2m",
                "relative_humidity_2m",
                "precipitation_probability",
                "precipitation",
                "weather_code",
                "wind_speed_10m",
            ]
        ),
        "forecast_days": 1,
        "timezone": timezone,
    }
    url = f"https://api.open-meteo.com/v1/forecast?{urlencode(params)}"

    with urlopen(url, timeout=10) as response:
        return json.load(response)


def print_hourly_weather(data: dict) -> None:
    hourly = data["hourly"]
    units = data.get("hourly_units", {})
    today = hourly["time"][0][:10] if hourly.get("time") else date.today().isoformat()

    print(f"Hourly weather for {today}")
    print(
        "time | temp | humidity | precipitation chance | precipitation | wind | weather"
    )
    print("-" * 92)

    for index, timestamp in enumerate(hourly["time"]):
        if not timestamp.startswith(today):
            continue

        weather_code = hourly["weather_code"][index]
        weather = WEATHER_CODES.get(weather_code, f"Code {weather_code}")

        print(
            f"{timestamp[11:16]} | "
            f"{hourly['temperature_2m'][index]}{units.get('temperature_2m', '')} | "
            f"{hourly['relative_humidity_2m'][index]}{units.get('relative_humidity_2m', '')} | "
            f"{hourly['precipitation_probability'][index]}{units.get('precipitation_probability', '')} | "
            f"{hourly['precipitation'][index]}{units.get('precipitation', '')} | "
            f"{hourly['wind_speed_10m'][index]}{units.get('wind_speed_10m', '')} | "
            f"{weather}"
        )


def get_today_temperature_series(data: dict) -> tuple[str, list[str], list[float], str]:
    hourly = data["hourly"]
    units = data.get("hourly_units", {})
    today = hourly["time"][0][:10] if hourly.get("time") else date.today().isoformat()

    times = []
    temperatures = []
    for index, timestamp in enumerate(hourly["time"]):
        if timestamp.startswith(today):
            times.append(timestamp[11:16])
            temperatures.append(hourly["temperature_2m"][index])

    return today, times, temperatures, units.get("temperature_2m", "degC")


def save_temperature_chart(data: dict, output_path: str) -> None:
    os.environ.setdefault("MPLCONFIGDIR", ".matplotlib-cache")
    os.makedirs(os.environ["MPLCONFIGDIR"], exist_ok=True)

    import matplotlib.pyplot as plt

    today, times, temperatures, unit = get_today_temperature_series(data)

    if not times:
        raise ValueError("No hourly temperature data found for today.")

    x_values = list(range(len(times)))

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(x_values, temperatures, marker="o", linewidth=2.2, color="#2563eb")
    ax.fill_between(
        x_values, temperatures, min(temperatures), color="#bfdbfe", alpha=0.45
    )

    ax.set_title(f"Hourly Temperature Forecast - {today}", fontsize=16, pad=14)
    ax.set_xlabel("Time")
    ax.set_ylabel(f"Temperature ({unit})")
    ax.set_xticks(x_values)
    ax.set_xticklabels(times)
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.tick_params(axis="x", rotation=45)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150)
    plt.close(fig)
    print(f"Saved temperature chart to {output_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fetch today's hourly weather forecast from Open-Meteo."
    )
    parser.add_argument("--latitude", type=float, default=37.5665, help="Latitude")
    parser.add_argument("--longitude", type=float, default=126.9780, help="Longitude")
    parser.add_argument(
        "--timezone",
        default="auto",
        help='Timezone such as "Asia/Seoul", "America/New_York", or "auto"',
    )
    parser.add_argument(
        "--output",
        default="today_temperature.png",
        help="Path for the saved temperature chart image",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    data = fetch_today_hourly(args.latitude, args.longitude, args.timezone)
    print_hourly_weather(data)
    save_temperature_chart(data, args.output)


if __name__ == "__main__":
    main()
