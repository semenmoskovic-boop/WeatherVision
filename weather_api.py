import requests

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: ("Ясно", "☀️"),
    1: ("Преимущественно ясно", "🌤️"),
    2: ("Переменная облачность", "⛅"),
    3: ("Пасмурно", "☁️"),
    45: ("Туман", "🌫️"),
    48: ("Изморозь / туман", "🌫️"),
    51: ("Лёгкая морось", "🌦️"),
    53: ("Морось", "🌦️"),
    55: ("Сильная морось", "🌧️"),
    56: ("Ледяная морось", "🌧️"),
    57: ("Сильная ледяная морось", "🌧️"),
    61: ("Небольшой дождь", "🌧️"),
    63: ("Дождь", "🌧️"),
    65: ("Сильный дождь", "🌧️"),
    66: ("Ледяной дождь", "🌧️"),
    67: ("Сильный ледяной дождь", "🌧️"),
    71: ("Небольшой снег", "🌨️"),
    73: ("Снег", "🌨️"),
    75: ("Сильный снег", "❄️"),
    77: ("Снежные зёрна", "🌨️"),
    80: ("Ливень", "🌦️"),
    81: ("Сильный ливень", "🌧️"),
    82: ("Очень сильный ливень", "⛈️"),
    85: ("Снегопад", "🌨️"),
    86: ("Сильный снегопад", "❄️"),
    95: ("Гроза", "⛈️"),
    96: ("Гроза с градом", "⛈️"),
    99: ("Сильная гроза с градом", "⛈️"),
}


class WeatherAPI:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "WeatherVision/1.1"})

    def search_city(self, query, country_code=None):
        """Search cities, optionally restricting results to an ISO country code."""
        query = (query or "").strip()
        if len(query) < 2:
            return []

        params = {
            "name": query,
            "count": 50,
            "language": "ru",
            "format": "json",
        }
        if country_code:
            country_code = country_code.strip().upper()
            params["countryCode"] = country_code

        response = self.session.get(GEO_URL, params=params, timeout=15)
        response.raise_for_status()
        results = response.json().get("results", [])

        # Дополнительная проверка на нашей стороне: не полагаемся только
        # на серверный фильтр API, чтобы города других стран не попадали в RU.
        if country_code:
            results = [
                place for place in results
                if place.get("country_code", "").upper() == country_code
            ]

        # Удаляем повторные записи одной и той же географической точки.
        unique = {}
        for place in results:
            latitude = round(float(place.get("latitude", 0)), 4)
            longitude = round(float(place.get("longitude", 0)), 4)
            key = (
                place.get("name", "").casefold(),
                place.get("country_code", "").upper(),
                place.get("admin1", "").casefold(),
                latitude,
                longitude,
            )
            unique[key] = place

        results = list(unique.values())

        # Сначала точное совпадение названия; при равенстве — более крупные города.
        results.sort(
            key=lambda place: (
                place.get("name", "").casefold() != query.casefold(),
                -(place.get("population") or 0),
                place.get("name", "").casefold(),
            )
        )
        return results[:10]

    def forecast(self, latitude, longitude):
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "is_day,precipitation,weather_code,wind_speed_10m,surface_pressure"
            ),
            "hourly": "temperature_2m,precipitation_probability,weather_code",
            "daily": (
                "weather_code,temperature_2m_max,temperature_2m_min,"
                "sunrise,sunset,uv_index_max,precipitation_probability_max"
            ),
            "forecast_days": 7,
            "timezone": "auto",
            "wind_speed_unit": "kmh",
        }
        response = self.session.get(FORECAST_URL, params=params, timeout=20)
        response.raise_for_status()
        return response.json()


def describe_code(code):
    try:
        return WEATHER_CODES.get(int(code), ("Неизвестно", "🌡️"))
    except (TypeError, ValueError):
        return ("Неизвестно", "🌡️")
