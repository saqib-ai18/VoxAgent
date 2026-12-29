import unittest

from backend.app.tools import calculate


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


if __name__ == "__main__":
    unittest.main()