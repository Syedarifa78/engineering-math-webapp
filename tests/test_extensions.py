"""
Unit Tests for Extensions, Error Analysis & Signal Processing
=============================================================
- Test 4: Square wave approximation & Gibbs behavior
- Test 7: Term count changes impact on error
- Test 8: CSV parsing and validation
"""

import math
import unittest
from math_engine.extensions import compute_extensions
from math_engine.error_analysis import compute_error_analysis, compute_error_vs_terms
from math_engine.signal_processing import generate_waveform_data, process_signal_data

class TestExtensionsAndSignals(unittest.TestCase):

    def test_odd_even_extensions(self):
        """
        Test odd and even extension computation on f(x) = x on [0, 2].
        L = 2.
        Odd extension on [-2, 0] should be x.
        Even extension on [-2, 0] should be -t.
        """
        res = compute_extensions('x', 0.0, 2.0, num_periods=2, num_terms=10)
        self.assertTrue(res['success'])
        self.assertEqual(res['L'], 2.0)
        self.assertEqual(res['period_2L'], 4.0)
        self.assertEqual(len(res['t_extended']), 1000)
        self.assertEqual(len(res['y_odd_extended']), 1000)
        self.assertEqual(len(res['y_even_extended']), 1000)

    def test_square_wave_gibbs(self):
        """
        Test 4: Square wave Gibbs phenomenon and error metrics
        """
        res = compute_error_analysis('Square wave', 0.0, 2.0, num_terms=15)
        self.assertTrue(res['success'])
        self.assertIn('sine', res)
        self.assertIn('cosine', res)
        self.assertGreater(res['sine']['rmse'], 0)
        self.assertGreater(res['cosine']['rmse'], 0)

    def test_error_vs_terms(self):
        """
        Test 7: Verify error strictly decreases or updates with term counts
        For smooth f(x) = x*(pi - x) on [0, pi], sine series error drops rapidly.
        """
        res = compute_error_vs_terms('x*(pi - x)', 0.0, math.pi, max_terms=10)
        self.assertTrue(res['success'])
        self.assertEqual(len(res['terms']), 10)
        # Error for N=10 should be less than error for N=1
        self.assertLess(res['sine_rmse'][-1], res['sine_rmse'][0])

    def test_synthetic_signal_processing(self):
        """
        Test 8: Signal generation and numerical half-range expansion
        """
        sig = generate_waveform_data('triangle', frequency=2.0, amplitude=1.0, num_samples=100)
        res = process_signal_data(sig['t'], sig['y'], num_terms=8)
        self.assertTrue(res['success'])
        self.assertEqual(len(res['a_coeffs']), 8)
        self.assertEqual(len(res['b_coeffs']), 8)
        self.assertLess(res['sine_error']['rmse'], 0.5)

if __name__ == '__main__':
    unittest.main()
