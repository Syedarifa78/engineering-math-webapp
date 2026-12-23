"""
API Integration Tests for FourierLab Flask Endpoints
====================================================
"""

import os
import sys
import io
import json
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import app

class TestFourierLabAPI(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        app.config['TESTING'] = True

    def test_api_presets(self):
        """GET /api/presets returns list of presets"""
        response = self.client.get('/api/presets')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertGreater(len(data['presets']), 0)

    def test_api_validate_valid(self):
        """POST /api/function/validate with valid expr"""
        payload = {'expression': 'x**2', 'a': 0, 'b': 'pi'}
        response = self.client.post('/api/function/validate', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('x', data)
        self.assertIn('y', data)

    def test_api_validate_invalid(self):
        """POST /api/function/validate with invalid expr"""
        payload = {'expression': 'x +* 2', 'a': 0, 'b': 1}
        response = self.client.post('/api/function/validate', json=payload)
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertFalse(data['success'])

    def test_api_fourier_sine(self):
        """POST /api/fourier/sine for f(x)=x"""
        payload = {'expression': 'x', 'a': 0, 'b': 'pi', 'num_terms': 5}
        response = self.client.post('/api/fourier/sine', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['type'], 'sine')
        self.assertEqual(len(data['coefficients']), 5)
        self.assertIn('tutor_steps', data)

    def test_api_fourier_cosine(self):
        """POST /api/fourier/cosine for f(x)=x"""
        payload = {'expression': 'x', 'a': 0, 'b': 'pi', 'num_terms': 5}
        response = self.client.post('/api/fourier/cosine', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['type'], 'cosine')
        self.assertIn('a0', data)
        self.assertEqual(len(data['coefficients']), 6) # a0 + 5 terms

    def test_api_fourier_both(self):
        """POST /api/fourier/both"""
        payload = {'expression': 'x', 'a': 0, 'b': 'pi', 'num_terms': 4}
        response = self.client.post('/api/fourier/both', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('sine', data)
        self.assertIn('cosine', data)

    def test_api_extension(self):
        """POST /api/extension"""
        payload = {'expression': 'x', 'a': 0, 'b': 2, 'num_periods': 2, 'num_terms': 5}
        response = self.client.post('/api/extension', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('y_odd_extended', data)
        self.assertIn('y_even_extended', data)

    def test_api_harmonics(self):
        """POST /api/harmonics"""
        payload = {'expression': 'x', 'a': 0, 'b': 'pi', 'type': 'sine', 'num_terms': 5}
        response = self.client.post('/api/harmonics', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertEqual(len(data['steps']), 5)

    def test_api_error_analysis(self):
        """POST /api/error-analysis"""
        payload = {'expression': 'x', 'a': 0, 'b': 'pi', 'num_terms': 5, 'include_progression': True}
        response = self.client.post('/api/error-analysis', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('winner', data)
        self.assertIn('progression', data)

    def test_api_signal_generate(self):
        """POST /api/signal/generate"""
        payload = {'waveform': 'square', 'frequency': 1.0, 'amplitude': 1.0, 'num_terms': 8}
        response = self.client.post('/api/signal/generate', json=payload)
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['success'])
        self.assertIn('y_sine_recon', data)

    def test_api_signal_upload(self):
        """POST /api/signal/upload with valid CSV bytes"""
        csv_bytes = b"t,y\n0.0,0.0\n0.25,1.0\n0.5,0.0\n0.75,-1.0\n1.0,0.0\n"
        data = {
            'signal_file': (io.BytesIO(csv_bytes), 'test.csv'),
            'num_terms': '5'
        }
        response = self.client.post('/api/signal/upload', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        res_data = json.loads(response.data)
        self.assertTrue(res_data['success'])
        self.assertEqual(len(res_data['b_coeffs']), 5)

if __name__ == '__main__':
    unittest.main()
