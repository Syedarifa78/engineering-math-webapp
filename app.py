"""
FourierLab Flask Web Application
================================
Real-time interactive engineering mathematics platform for
Approximation of Periodic Functions Using Half-Range Sine and Cosine Series.
"""

import os
import math
import numpy as np
import sympy as sp
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename

from math_engine import (
    parse_math_expression,
    calculate_sine_series,
    calculate_cosine_series,
    calculate_both_series,
    evaluate_function_grid,
    compute_extensions,
    compute_error_analysis,
    compute_error_vs_terms,
    process_signal_data,
    generate_waveform_data
)
from math_engine.fourier import PREDEFINED_FUNCTIONS, to_sympy_limit, get_shifted_function, calculate_sine_coefficient, calculate_cosine_coefficient_a0, calculate_cosine_coefficient_an
from math_engine.signal_processing import parse_csv_signal

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5 MB max file upload
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'static', 'assets')

def extract_interval_limits(req_data):
    """Safely extracts limits a and b from JSON request, handling strings like 'pi', '2*pi', or numbers."""
    raw_a = req_data.get('a', 0.0)
    raw_b = req_data.get('b', math.pi)
    
    # Check if empty strings
    if str(raw_a).strip() == '':
        raw_a = 0.0
    if str(raw_b).strip() == '':
        raw_b = math.pi
        
    return raw_a, raw_b

@app.route('/')
def index():
    """Renders the main FourierLab dashboard."""
    return render_template('index.html')

@app.route('/api/presets', methods=['GET'])
def get_presets():
    """Returns available predefined functions with academic descriptions."""
    presets = []
    for k, v in PREDEFINED_FUNCTIONS.items():
        presets.append({
            'key': k,
            'name': v['name'],
            'expr': v['expr'],
            'default_a': v['a'],
            'default_b': v['b'] if not math.isclose(v['b'], math.pi) else 'pi'
        })
    return jsonify({'success': True, 'presets': presets})

@app.route('/api/function/validate', methods=['POST'])
def validate_function():
    """
    Validates a mathematical expression and interval.
    Returns domain properties, shifted period, and sample grid for plotting original f(x).
    """
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)

    parsed_expr, err = parse_math_expression(expr_str, raw_a, raw_b)
    if err:
        return jsonify({'success': False, 'error': err}), 400

    try:
        g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float = get_shifted_function(parsed_expr, raw_a, raw_b)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

    x_vals, y_vals = evaluate_function_grid(parsed_expr, a_float, b_float, num_points=300)

    return jsonify({
        'success': True,
        'expression': expr_str,
        'latex': sp.latex(parsed_expr),
        'a': a_float,
        'b': b_float,
        'L': L_float,
        'period_2L': 2.0 * L_float,
        'x': x_vals,
        'y': y_vals
    })

@app.route('/api/fourier/sine', methods=['POST'])
def fourier_sine():
    """Calculates half-range Fourier Sine Series."""
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)
    num_terms = int(data.get('num_terms', 10))

    result = calculate_sine_series(expr_str, raw_a, raw_b, num_terms=num_terms)
    if not result.get('success'):
        return jsonify(result), 400
    return jsonify(result)

@app.route('/api/fourier/cosine', methods=['POST'])
def fourier_cosine():
    """Calculates half-range Fourier Cosine Series."""
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)
    num_terms = int(data.get('num_terms', 10))

    result = calculate_cosine_series(expr_str, raw_a, raw_b, num_terms=num_terms)
    if not result.get('success'):
        return jsonify(result), 400
    return jsonify(result)

@app.route('/api/fourier/both', methods=['POST'])
def fourier_both():
    """Calculates both Sine and Cosine series for simultaneous comparison."""
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)
    num_terms = int(data.get('num_terms', 10))

    result = calculate_both_series(expr_str, raw_a, raw_b, num_terms=num_terms)
    if not result.get('success'):
        return jsonify(result), 400
    return jsonify(result)

@app.route('/api/extension', methods=['POST'])
def extensions():
    """Calculates odd and even periodic extensions."""
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)
    num_periods = int(data.get('num_periods', 2))
    num_terms = int(data.get('num_terms', 15))

    result = compute_extensions(expr_str, raw_a, raw_b, num_periods=num_periods, num_terms=num_terms)
    if not result.get('success'):
        return jsonify(result), 400
    return jsonify(result)

@app.route('/api/harmonics', methods=['POST'])
def harmonic_reconstruction():
    """
    Returns step-by-step cumulative harmonics for live reconstruction animation.
    Provides each harmonic individual wave and cumulative sum S_k(x) or C_k(x) for k=1..N.
    """
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)
    series_type = data.get('type', 'sine').lower()
    num_terms = max(1, min(50, int(data.get('num_terms', 15))))

    expr, err = parse_math_expression(expr_str, raw_a, raw_b)
    if err:
        return jsonify({'success': False, 'error': err}), 400

    try:
        g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float = get_shifted_function(expr, raw_a, raw_b)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

    x_vals, y_orig = evaluate_function_grid(expr, a_float, b_float, num_points=300)
    x_arr = np.asarray(x_vals)
    t_arr = x_arr - a_float

    harmonics_steps = []
    
    if series_type == 'cosine':
        a0_val, a0_latex, a0_sym = calculate_cosine_coefficient_a0(g_t, L_sym, L_float, t_sym)
        cum_y = np.full_like(x_arr, a0_val / 2.0)
        
        # Step 0: DC component
        harmonics_steps.append({
            'k': 0,
            'name': 'DC Term (a₀/2)',
            'coeff_name': 'a₀',
            'coeff_val': round(a0_val, 6),
            'harmonic_y': [round(a0_val / 2.0, 6)] * len(x_vals),
            'cumulative_y': cum_y.tolist()
        })

        for n in range(1, num_terms + 1):
            an_val, an_latex, an_sym = calculate_cosine_coefficient_an(g_t, L_sym, L_float, t_sym, n)
            harm_wave = an_val * np.cos(n * np.pi * t_arr / L_float)
            cum_y += harm_wave
            harmonics_steps.append({
                'k': n,
                'name': f'Harmonic {n} [cos({n}πt/L)]',
                'coeff_name': f'a_{{{n}}}',
                'coeff_val': round(an_val, 6),
                'harmonic_y': harm_wave.tolist(),
                'cumulative_y': cum_y.tolist()
            })
    else:
        cum_y = np.zeros_like(x_arr)
        for n in range(1, num_terms + 1):
            bn_val, bn_latex, bn_sym = calculate_sine_coefficient(g_t, L_sym, L_float, t_sym, n)
            harm_wave = bn_val * np.sin(n * np.pi * t_arr / L_float)
            cum_y += harm_wave
            harmonics_steps.append({
                'k': n,
                'name': f'Harmonic {n} [sin({n}πt/L)]',
                'coeff_name': f'b_{{{n}}}',
                'coeff_val': round(bn_val, 6),
                'harmonic_y': harm_wave.tolist(),
                'cumulative_y': cum_y.tolist()
            })

    return jsonify({
        'success': True,
        'expression': expr_str,
        'series_type': series_type,
        'a': a_float,
        'b': b_float,
        'L': L_float,
        'x': x_vals,
        'y_original': y_orig,
        'steps': harmonics_steps,
        'total_harmonics': num_terms
    })

@app.route('/api/error-analysis', methods=['POST'])
def error_analysis_endpoint():
    """Performs MAE, RMSE and convergence analysis."""
    data = request.get_json(force=True, silent=True) or {}
    expr_str = data.get('expression', 'x')
    raw_a, raw_b = extract_interval_limits(data)
    num_terms = int(data.get('num_terms', 10))
    include_progression = bool(data.get('include_progression', True))

    res = compute_error_analysis(expr_str, raw_a, raw_b, num_terms=num_terms)
    if not res.get('success'):
        return jsonify(res), 400

    if include_progression:
        prog_res = compute_error_vs_terms(expr_str, raw_a, raw_b, max_terms=min(25, max(num_terms, 15)))
        if prog_res.get('success'):
            res['progression'] = prog_res

    return jsonify(res)

@app.route('/api/signal/generate', methods=['POST'])
def generate_signal():
    """Generates synthetic periodic signal and computes half-range Fourier approximation."""
    data = request.get_json(force=True, silent=True) or {}
    waveform = data.get('waveform', 'sine')
    frequency = float(data.get('frequency', 1.0))
    amplitude = float(data.get('amplitude', 1.0))
    num_terms = int(data.get('num_terms', 15))
    noise = float(data.get('noise', 0.0))

    synth = generate_waveform_data(waveform, frequency, amplitude, num_samples=200, noise_level=noise)
    processed = process_signal_data(synth['t'], synth['y'], num_terms=num_terms)
    if not processed.get('success'):
        return jsonify(processed), 400

    synth.update(processed)
    return jsonify(synth)

@app.route('/api/signal/upload', methods=['POST'])
def upload_signal_csv():
    """Uploads and analyzes real-world sampled periodic signal CSV."""
    if 'signal_file' not in request.files:
        return jsonify({'success': False, 'error': 'No file part in upload request.'}), 400

    file = request.files['signal_file']
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No selected file.'}), 400

    num_terms = int(request.form.get('num_terms', 15))

    t_vals, y_vals, parse_err = parse_csv_signal(file)
    if parse_err:
        return jsonify({'success': False, 'error': parse_err}), 400

    processed = process_signal_data(t_vals, y_vals, num_terms=num_terms)
    if not processed.get('success'):
        return jsonify(processed), 400

    return jsonify(processed)

@app.route('/api/sample-csv/<filename>', methods=['GET'])
def download_sample_csv(filename):
    """Serves sample CSV signal files for quick student experimentation."""
    safe_name = secure_filename(filename)
    return send_from_directory(app.config['UPLOAD_FOLDER'], safe_name, as_attachment=True)

if __name__ == '__main__':
    print("==================================================================")
    print(" FourierLab: Advanced Half-Range Fourier Analysis Platform ")
    print(" Running at http://127.0.0.1:5000/ ")
    print("==================================================================")
    app.run(host='127.0.0.1', port=5000, debug=True)
