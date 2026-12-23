"""
Signal Processing Engine
========================
Handles numerical Fourier approximation of discrete periodic signals:
- Synthesizing standard waveforms (Sine, Square, Triangle, Sawtooth, ECG-like pulse)
- Parsing and validating uploaded CSV sampled-data files
- Numerical coefficient computation via trapezoidal quadrature
- Signal reconstruction, harmonic decomposition, and error metrics
"""

import io
import math
import numpy as np
import pandas as pd

def generate_waveform_data(waveform_type: str, frequency: float = 1.0, amplitude: float = 1.0,
                           num_samples: int = 200, noise_level: float = 0.0):
    """
    Generates one period of a standard synthetic signal.
    """
    period = 1.0 / frequency if frequency > 0 else 1.0
    t = np.linspace(0, period, num_samples, endpoint=False)
    
    waveform_type = waveform_type.lower()
    if waveform_type == 'sine':
        y = amplitude * np.sin(2.0 * np.pi * frequency * t)
    elif waveform_type == 'square':
        y = amplitude * np.sign(np.sin(2.0 * np.pi * frequency * t))
        # At zero crossings replace with 0 or 1
        y[y == 0] = 1.0
    elif waveform_type == 'triangle':
        # Standard symmetric triangle wave between -amplitude and +amplitude
        phase = (t * frequency) % 1.0
        y = amplitude * (2.0 * np.abs(2.0 * (phase - np.floor(phase + 0.5))) - 1.0)
    elif waveform_type == 'sawtooth':
        # Ramp from -amplitude to +amplitude
        phase = (t * frequency) % 1.0
        y = amplitude * (2.0 * phase - 1.0)
    elif waveform_type == 'ecg':
        # Synthetic cardiac-like periodic pulse
        phase = (t * frequency) % 1.0
        # P-wave, QRS complex, T-wave
        p_wave = 0.25 * np.exp(-((phase - 0.2) ** 2) / 0.002)
        qrs = 1.2 * np.exp(-((phase - 0.4) ** 2) / 0.0005) - 0.25 * np.exp(-((phase - 0.38) ** 2) / 0.0002)
        t_wave = 0.35 * np.exp(-((phase - 0.65) ** 2) / 0.005)
        y = amplitude * (p_wave + qrs + t_wave)
    else:
        y = amplitude * np.sin(2.0 * np.pi * frequency * t)

    if noise_level > 0.0:
        noise = np.random.normal(0, noise_level * amplitude, size=len(y))
        y = y + noise

    return {
        'waveform': waveform_type,
        't': t.tolist(),
        'y': y.tolist(),
        'period': period,
        'frequency': frequency,
        'amplitude': amplitude
    }

def process_signal_data(t_vals, y_vals, num_terms: int = 15, series_choice: str = 'both'):
    """
    Computes numerical half-range Fourier series from discrete sampled points (t_k, y_k).
    Uses trapezoidal quadrature for numerical integration.
    """
    t_arr = np.asarray(t_vals, dtype=float)
    y_arr = np.asarray(y_vals, dtype=float)

    if len(t_arr) < 4:
        return {'success': False, 'error': 'Signal must contain at least 4 sample points.'}

    # Sort in ascending order of time
    sort_idx = np.argsort(t_arr)
    t_arr = t_arr[sort_idx]
    y_arr = y_arr[sort_idx]

    t0 = float(t_arr[0])
    t1 = float(t_arr[-1])
    L = t1 - t0
    if L <= 0:
        return {'success': False, 'error': 'Invalid signal time span (t_max <= t_min).'}

    # Shifted time coordinate t_shift in [0, L]
    t_shift = t_arr - t0
    num_terms = max(1, min(40, int(num_terms)))

    # Numerical integration: Trapezoidal rule
    # a0 = (2/L) * ∫ y(t) dt
    trapz_func = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
    a0 = (2.0 / L) * trapz_func(y_arr, t_shift)

    a_coeffs = []
    b_coeffs = []
    sine_harmonics = []
    cos_harmonics = []

    # Fine evaluation grid for smooth reconstruction
    t_fine = np.linspace(t0, t1, 400)
    t_fine_shift = t_fine - t0

    for n in range(1, num_terms + 1):
        # Cosine coefficient: an = (2/L) * ∫ y(t) * cos(n*pi*t/L) dt
        cos_basis = np.cos(n * np.pi * t_shift / L)
        an = (2.0 / L) * trapz_func(y_arr * cos_basis, t_shift)
        a_coeffs.append(float(an))

        # Sine coefficient: bn = (2/L) * ∫ y(t) * sin(n*pi*t/L) dt
        sin_basis = np.sin(n * np.pi * t_shift / L)
        bn = (2.0 / L) * trapz_func(y_arr * sin_basis, t_shift)
        b_coeffs.append(float(bn))

        if n <= 5:
            sine_harmonics.append({
                'n': n,
                'name': f"Sine Harmonic {n}",
                'y': (bn * np.sin(n * np.pi * t_fine_shift / L)).tolist(),
                'coeff': round(float(bn), 5)
            })
            cos_harmonics.append({
                'n': n,
                'name': f"Cosine Harmonic {n}",
                'y': (an * np.cos(n * np.pi * t_fine_shift / L)).tolist(),
                'coeff': round(float(an), 5)
            })

    # Reconstruct on fine grid
    y_sine_fine = np.zeros_like(t_fine_shift)
    for n, bn in enumerate(b_coeffs, start=1):
        y_sine_fine += bn * np.sin(n * np.pi * t_fine_shift / L)

    y_cos_fine = np.full_like(t_fine_shift, a0 / 2.0)
    for n, an in enumerate(a_coeffs, start=1):
        y_cos_fine += an * np.cos(n * np.pi * t_fine_shift / L)

    # Interpolate true signal on fine grid for error computation
    y_true_fine = np.interp(t_fine, t_arr, y_arr)

    # Errors
    sine_mae = float(np.mean(np.abs(y_true_fine - y_sine_fine)))
    sine_rmse = float(np.sqrt(np.mean((y_true_fine - y_sine_fine) ** 2)))
    cos_mae = float(np.mean(np.abs(y_true_fine - y_cos_fine)))
    cos_rmse = float(np.sqrt(np.mean((y_true_fine - y_cos_fine) ** 2)))

    return {
        'success': True,
        't_orig': t_arr.tolist(),
        'y_orig': y_arr.tolist(),
        't_fine': t_fine.tolist(),
        'y_true_fine': y_true_fine.tolist(),
        'L': L,
        't0': t0,
        't1': t1,
        'num_samples': len(t_arr),
        'num_terms': num_terms,
        'a0': round(float(a0), 6),
        'a_coeffs': [round(c, 6) for c in a_coeffs],
        'b_coeffs': [round(c, 6) for c in b_coeffs],
        'y_sine_recon': y_sine_fine.tolist(),
        'y_cos_recon': y_cos_fine.tolist(),
        'sine_harmonics': sine_harmonics,
        'cos_harmonics': cos_harmonics,
        'sine_error': {'mae': round(sine_mae, 6), 'rmse': round(sine_rmse, 6)},
        'cos_error': {'mae': round(cos_mae, 6), 'rmse': round(cos_rmse, 6)},
        'note': "Calculated via numerical trapezoidal quadrature on sampled discrete points. Note that discrete sampling limits harmonic resolution due to the Nyquist criterion."
    }

def parse_csv_signal(file_storage):
    """
    Validates and extracts time and amplitude channels from an uploaded CSV file.
    """
    try:
        content = file_storage.read().decode('utf-8', errors='replace')
        df = pd.read_csv(io.StringIO(content))
        
        if df.empty:
            return None, None, "The uploaded CSV file is empty."
            
        # Drop completely empty rows or columns
        df = df.dropna(how='all').dropna(axis=1, how='all')

        if df.shape[1] < 2:
            # If only 1 column, assume index as time
            t = np.arange(len(df), dtype=float)
            y = pd.to_numeric(df.iloc[:, 0], errors='coerce').dropna().values
            t = t[:len(y)]
        else:
            # Try to identify time and amplitude columns
            col_names = [str(c).lower().strip() for c in df.columns]
            t_col_idx = 0
            y_col_idx = 1
            for idx, col in enumerate(col_names):
                if 'time' in col or 't' == col or 'x' in col:
                    t_col_idx = idx
                elif 'signal' in col or 'amplitude' in col or 'amp' in col or 'y' in col or 'v' in col:
                    y_col_idx = idx

            # Ensure numeric conversion
            t = pd.to_numeric(df.iloc[:, t_col_idx], errors='coerce')
            y = pd.to_numeric(df.iloc[:, y_col_idx], errors='coerce')
            valid_mask = (~t.isna()) & (~y.isna()) & np.isfinite(t) & np.isfinite(y)
            t = t[valid_mask].values
            y = y[valid_mask].values

        if len(t) < 4:
            return None, None, f"Insufficient valid numeric data points found ({len(t)} found, minimum 4 required)."

        return t.tolist(), y.tolist(), None
    except Exception as e:
        return None, None, f"Failed to parse CSV file: {str(e)}"
