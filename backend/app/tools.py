import ast
import json
import math
import operator
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


# Supported arithmetic operations
BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

MAX_RESULT = 1e100


def _evaluate(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric values are allowed.")

        if abs(node.value) > MAX_RESULT:
            raise ValueError("Number is too large.")

        return node.value

    if isinstance(node, ast.BinOp):
        operation = BINARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported arithmetic operation.")

        left = _evaluate(node.left)
        right = _evaluate(node.right)

        if isinstance(node.op, ast.Pow):
            if abs(right) > 100 or abs(left) > 1e10:
                raise ValueError("Exponent is too large.")

        result = operation(left, right)

        if not math.isfinite(result) or abs(result) > MAX_RESULT:
            raise ValueError("Result is too large or invalid.")

        return result

    if isinstance(node, ast.UnaryOp):
        operation = UNARY_OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported unary operation.")

        return operation(_evaluate(node.operand))

    raise ValueError("Invalid or unsupported expression.")


def calculate(expression: str):
    if not isinstance(expression, str) or not expression.strip():
        raise ValueError("Expression cannot be empty.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")

        if sum(1 for _ in ast.walk(tree)) > 50:
            raise ValueError("Expression is too complex.")

        return _evaluate(tree.body)

    except (SyntaxError, ZeroDivisionError, OverflowError, TypeError) as exc:
        raise ValueError("Invalid mathematical expression.") from exc


def get_current_weather(city: str) -> dict:
    """Get current weather information for a city using Open-Meteo."""

    if not isinstance(city, str) or not city.strip():
        raise ValueError("City name cannot be empty.")

    city = city.strip()

    # Find city coordinates.
    geocoding_url = (
        "https://geocoding-api.open-meteo.com/v1/search?"
        + urlencode({"name": city, "count": 1, "language": "en"})
    )

    with urlopen(geocoding_url, timeout=10) as response:
        location_data = json.load(response)

    results = location_data.get("results")

    if not results:
        raise ValueError(f"City '{city}' was not found.")

    location = results[0]

    # Fetch current weather.
    weather_params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current": (
            "temperature_2m,apparent_temperature,"
            "relative_humidity_2m,wind_speed_10m,weather_code"
        ),
    }

    weather_url = (
        "https://api.open-meteo.com/v1/forecast?"
        + urlencode(weather_params)
    )

    with urlopen(weather_url, timeout=10) as response:
        weather_data = json.load(response)

    current = weather_data["current"]

    weather_codes = {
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
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm",
    }

    return {
        "city": location["name"],
        "country": location.get("country", ""),
        "temperature_c": current["temperature_2m"],
        "feels_like_c": current["apparent_temperature"],
        "humidity_percent": current["relative_humidity_2m"],
        "wind_speed_kmh": current["wind_speed_10m"],
        "conditions": weather_codes.get(
            current["weather_code"],
            "Unknown conditions",
        ),
    }


def get_current_time(timezone: str) -> dict:
    """Get the current date and time in a specified timezone."""

    if not isinstance(timezone, str) or not timezone.strip():
        raise ValueError("Timezone cannot be empty.")

    try:
        current_time = datetime.now(ZoneInfo(timezone.strip()))

    except (ZoneInfoNotFoundError, ValueError, TypeError) as exc:
        raise ValueError("Invalid timezone.") from exc

    return {
        "timezone": timezone.strip(),
        "date": current_time.strftime("%Y-%m-%d"),
        "time": current_time.strftime("%H:%M:%S"),
    }