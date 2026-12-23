"""
Unit Tests for Fourier Engine
=============================
Verifies analytical solutions according to Section 14 of specification:
- Test 1: f(x) = x on [0, pi]
- Test 2: f(x) = x^2 on [0, pi]
- Test 3: f(x) = sin(x) on [0, pi]
- Test 5: f(x) = x on [-2, 2] (shifted interval)
- Test 6: Invalid mathematical expressions
"""

import math
import unittest
from math_engine.fourier import (
    parse_math_expression,
    calculate_sine_series,
    calculate_cosine_series,
    calculate_both_series
)

class TestFourierEngine(unittest.TestCase):

    def test_linear_function_sine_and_cosine(self):
        """
        Test 1: f(x) = x on [0, pi]
        Analytical Sine coefficients: b_n = 2/n * (-1)^(n+1)
          b_1 = 2.0
          b_2 = -1.0
          b_3 = 2/3 ≈ 0.666667
          b_4 = -0.5
          b_5 = 0.4
        Analytical Cosine coefficients:
          a_0 = pi ≈ 3.14159265
          a_n = -4 / (pi * n^2) for odd n; 0 for even n
        """
        # Sine Series
        res_sine = calculate_sine_series('x', 0.0, math.pi, num_terms=5)
        self.assertTrue(res_sine['success'])
        coeffs = [c['value'] for c in res_sine['coefficients']]
        self.assertAlmostEqual(coeffs[0], 2.0, places=3)
        self.assertAlmostEqual(coeffs[1], -1.0, places=3)
        self.assertAlmostEqual(coeffs[2], 2.0 / 3.0, places=3)
        self.assertAlmostEqual(coeffs[3], -0.5, places=3)
        self.assertAlmostEqual(coeffs[4], 0.4, places=3)

        # Cosine Series
        res_cos = calculate_cosine_series('x', 0.0, math.pi, num_terms=5)
        self.assertTrue(res_cos['success'])
        self.assertAlmostEqual(res_cos['a0'], math.pi, places=3)
        a_coeffs = [c['value'] for c in res_cos['coefficients'][1:]] # skip a0
        # a_1 = -4 / pi ≈ -1.27324
        self.assertAlmostEqual(a_coeffs[0], -4.0 / math.pi, places=3)
        # a_2 = 0
        self.assertAlmostEqual(a_coeffs[1], 0.0, places=3)
        # a_3 = -4 / (9*pi) ≈ -0.14147
        self.assertAlmostEqual(a_coeffs[2], -4.0 / (9.0 * math.pi), places=3)
        # a_4 = 0
        self.assertAlmostEqual(a_coeffs[3], 0.0, places=3)
        # a_5 = -4 / (25*pi) ≈ -0.05093
        self.assertAlmostEqual(a_coeffs[4], -4.0 / (25.0 * math.pi), places=3)

    def test_quadratic_function(self):
        """
        Test 2: f(x) = x^2 on [0, pi]
        Analytical Cosine:
          a_0 = (2/pi) * [pi^3 / 3] = 2*pi^2 / 3 ≈ 6.579736
          a_n = 4 * (-1)^n / n^2
            a_1 = -4.0
            a_2 = 1.0
            a_3 = -4/9 ≈ -0.444444
            a_4 = 0.25
        """
        res_cos = calculate_cosine_series('x**2', 0.0, math.pi, num_terms=4)
        self.assertTrue(res_cos['success'])
        expected_a0 = (2.0 * math.pi**2) / 3.0
        self.assertAlmostEqual(res_cos['a0'], expected_a0, places=3)
        a_coeffs = [c['value'] for c in res_cos['coefficients'][1:]]
        self.assertAlmostEqual(a_coeffs[0], -4.0, places=3)
        self.assertAlmostEqual(a_coeffs[1], 1.0, places=3)
        self.assertAlmostEqual(a_coeffs[2], -4.0 / 9.0, places=3)
        self.assertAlmostEqual(a_coeffs[3], 4.0 / 16.0, places=3)

    def test_pure_sine_function(self):
        """
        Test 3: f(x) = sin(x) on [0, pi]
        Since sin(x) is orthogonal to sin(nx) for n >= 2:
          b_1 = 1.0
          b_n = 0.0 for all n >= 2
        """
        res_sine = calculate_sine_series('sin(x)', 0.0, math.pi, num_terms=6)
        self.assertTrue(res_sine['success'])
        coeffs = [c['value'] for c in res_sine['coefficients']]
        self.assertAlmostEqual(coeffs[0], 1.0, places=3)
        for n in range(1, 6):
            self.assertAlmostEqual(coeffs[n], 0.0, places=3)

    def test_shifted_interval(self):
        """
        Test 5: f(x) = x on [-2, 2]
        Interval length L = 2 - (-2) = 4.
        Shifted coordinate: t = x - (-2) = x + 2 in [0, 4].
        g(t) = t - 2.
        Cosine a0 = (2/4) * int_0^4 (t - 2) dt = 0.0.
        """
        res_cos = calculate_cosine_series('x', -2.0, 2.0, num_terms=4)
        self.assertTrue(res_cos['success'])
        self.assertEqual(res_cos['L'], 4.0)
        self.assertAlmostEqual(res_cos['a0'], 0.0, places=3)

    def test_invalid_expressions(self):
        """
        Test 6: Invalid mathematical expression handling
        """
        # Syntax error
        expr, err = parse_math_expression('x +* 3', 0.0, 1.0)
        self.assertIsNotNone(err)
        self.assertIsNone(expr)

        # Disallowed variable
        expr2, err2 = parse_math_expression('y + 3', 0.0, 1.0)
        self.assertIsNotNone(err2)
        self.assertTrue('disallowed' in err2.lower() or 'variable' in err2.lower())

        # Empty string
        expr3, err3 = parse_math_expression('', 0.0, 1.0)
        self.assertIsNotNone(err3)

if __name__ == '__main__':
    unittest.main()
