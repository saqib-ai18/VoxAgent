import io
import json
import unittest
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

from backend.app.tools import (
    calculate,
    get_current_time,
    get_current_weather,
)


class CalculatorTests(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(calculate("10 + 5"), 15)

    def test_subtraction(self):
        self.assertEqual(calculate("10 - 5"), 5)

    def test_multiplication(self):
        self.assertEqual(calculate("10 * 5"), 50)

    def test_division(self):
        self.assertEqual(calculate("10 / 4"), 2.5)

    def test_modulo(self):
        self.assertEqual(calculate("10 % 3"), 1)

    def test_power(self):
        self.assertEqual(calculate("2 ** 5"), 32)

    def test_parentheses(self):
        self.assertEqual(calculate("(10 + 5) * 2"), 30)

    def test_decimal_numbers(self):
        self.assertEqual(calculate("2.5 * 4"), 10.0)

    def test_unary_negative(self):
        self.assertEqual(calculate("-10 + 5"), -5)

    def test_division_by_zero(self):
        with self.assertRaises(ValueError):
            calculate("10 / 0")

    def test_rejects_python_code(self):
        with self.assertRaises(ValueError):
            calculate("__import__('os').system('dir')")

    def test_rejects_unsupported_operations(self):
        with self.assertRaises(ValueError):
            calculate("10 // 3")

    def test_rejects_excessive_power(self):
        with self.assertRaises(ValueError):
            calculate("2 ** 1000")


class WeatherTests(unittest.TestCase):

    @patch("backend.app.tools.urlopen")
    def test_get_current_weather(self, mock_urlopen):

        geocoding_response = {
            "results": [
                {
                    "name": "Bengaluru",
                    "country": "India",
                    "latitude": 12.97,
                    "longitude": 77.59,
                }
            ]
        }

        weather_response = {
            "current": {
                "temperature_2m": 25.5,
                "apparent_temperature": 27.0,
                "relative_humidity_2m": 60,
                "wind_speed_10m": 12.5,
                "weather_code": 0,
            }
        }

        mock_urlopen.side_effect = [
            io.BytesIO(json.dumps(geocoding_response).encode()),
            io.BytesIO(json.dumps(weather_response).encode()),
        ]

        result = get_current_weather("Bengaluru")

        self.assertEqual(result["city"], "Bengaluru")
        self.assertEqual(result["temperature_c"], 25.5)
        self.assertEqual(result["conditions"], "Clear sky")

    @patch("backend.app.tools.urlopen")
    def test_city_not_found(self, mock_urlopen):

        mock_urlopen.return_value = io.BytesIO(
            json.dumps({"results": []}).encode()
        )

        with self.assertRaises(ValueError):
            get_current_weather("UnknownCity123")


class TimeTests(unittest.TestCase):

    @patch("backend.app.tools.datetime")
    def test_get_current_time(self, mock_datetime):

        mock_datetime.now.return_value = datetime(
            2025, 1, 1, 12, 30,
            tzinfo=ZoneInfo("Asia/Kolkata"),
        )

        result = get_current_time("Asia/Kolkata")

        self.assertEqual(result["timezone"], "Asia/Kolkata")
        self.assertEqual(result["time"], "12:30:00")

    def test_invalid_timezone(self):

        with self.assertRaises(ValueError):
            get_current_time("Invalid/Timezone")


if __name__ == "__main__":
    unittest.main()