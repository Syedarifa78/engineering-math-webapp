"""
Error Analysis Engine
=====================
Computes Mean Absolute Error (MAE), Root Mean Square Error (RMSE),
pointwise error distributions, and convergence curves across varying harmonic counts (N).
"""

import numpy as np
from .fourier import (
    parse_math_expression,
    get_shifted_function,
    evaluate_function_grid,
    calculate_sine_series,
    calculate_cosine_series,
    reconstruct_sine_series,
    reconstruct_cosine_series,
    calculate_sine_coefficient,
    calculate_cosine_coefficient_a0,
    calculate_cosine_coefficient_an
)

def compute_metrics(y_true, y_pred):
    """
    Computes MAE, RMSE, and Max Absolute Error between true signal and approximation.
    """
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)
    diff = np.abs(y_t - y_p)
    mae = float(np.mean(diff))
    rmse = float(np.sqrt(np.mean((y_t - y_p) ** 2)))
    max_err = float(np.max(diff))
    return mae, rmse, max_err, diff.tolist()

def compute_error_analysis(expr_str: str, a=0.0, b=1.0, num_terms: int = 10, num_grid_points: int = 500):
    """
    Performs comprehensive error evaluation for both Sine and Cosine series at the given N.
    """
    expr, err = parse_math_expression(expr_str, a, b)
    if err:
        return {'success': False, 'error': err}

    sine_data = calculate_sine_series(expr_str, a, b, num_terms, num_grid_points)
    cosine_data = calculate_cosine_series(expr_str, a, b, num_terms, num_grid_points)

    if not sine_data.get('success'):
        return sine_data
    if not cosine_data.get('success'):
        return cosine_data

    x = sine_data['x']
    y_orig = sine_data['y_original']
    y_sine = sine_data['y_approx']
    y_cosine = cosine_data['y_approx']

    sine_mae, sine_rmse, sine_max, sine_diff = compute_metrics(y_orig, y_sine)
    cos_mae, cos_rmse, cos_max, cos_diff = compute_metrics(y_orig, y_cosine)

    # Determine superior expansion based on RMSE
    if abs(sine_rmse - cos_rmse) < 1e-6:
        verdict = "Both expansions perform with virtually identical accuracy on this function."
        winner = "Tied"
    elif cos_rmse < sine_rmse:
        pct = ((sine_rmse - cos_rmse) / sine_rmse) * 100.0 if sine_rmse > 0 else 0.0
        verdict = f"Half-Range Cosine Series is superior with {pct:.1f}% lower RMSE error. This commonly occurs because the even extension avoids forced boundary zeroes at x = a and x = b."
        winner = "Cosine Series"
    else:
        pct = ((cos_rmse - sine_rmse) / cos_rmse) * 100.0 if cos_rmse > 0 else 0.0
        verdict = f"Half-Range Sine Series is superior with {pct:.1f}% lower RMSE error. The odd extension matches the function's boundary or odd symmetry characteristics better."
        winner = "Sine Series"

    return {
        'success': True,
        'expression': expr_str,
        'a': sine_data['a'],
        'b': sine_data['b'],
        'L': sine_data['L'],
        'num_terms': num_terms,
        'x': x,
        'y_original': y_orig,
        'sine': {
            'y_approx': y_sine,
            'mae': round(sine_mae, 6),
            'rmse': round(sine_rmse, 6),
            'max_error': round(sine_max, 6),
            'pointwise_error': sine_diff
        },
        'cosine': {
            'y_approx': y_cosine,
            'mae': round(cos_mae, 6),
            'rmse': round(cos_rmse, 6),
            'max_error': round(cos_max, 6),
            'pointwise_error': cos_diff
        },
        'verdict': verdict,
        'winner': winner
    }

def compute_error_vs_terms(expr_str: str, a=0.0, b=1.0, max_terms: int = 25, num_grid_points: int = 300):
    """
    Computes MAE and RMSE progression for N = 1 to max_terms for both Sine and Cosine series.
    Provides data to plot convergence curves.
    """
    expr, err = parse_math_expression(expr_str, a, b)
    if err:
        return {'success': False, 'error': err}

    try:
        g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float = get_shifted_function(expr, a, b)
    except Exception as e:
        return {'success': False, 'error': str(e)}

    x_vals, y_orig = evaluate_function_grid(expr, a_float, b_float, num_points=num_grid_points)
    x_arr = np.asarray(x_vals)
    t_arr = x_arr - a_float
    y_true = np.asarray(y_orig)

    max_terms = max(1, min(30, int(max_terms)))

    # Precompute coefficients up to max_terms
    b_coeffs = []
    a_coeffs = []
    a0_val, _, _ = calculate_cosine_coefficient_a0(g_t, L_sym, L_float, t_sym)

    for n in range(1, max_terms + 1):
        bn, _, _ = calculate_sine_coefficient(g_t, L_sym, L_float, t_sym, n)
        an, _, _ = calculate_cosine_coefficient_an(g_t, L_sym, L_float, t_sym, n)
        b_coeffs.append(bn)
        a_coeffs.append(an)

    terms_list = []
    sine_mae_list = []
    sine_rmse_list = []
    cos_mae_list = []
    cos_rmse_list = []

    # Iteratively accumulate reconstruction
    y_sine_cum = np.zeros_like(x_arr)
    y_cos_cum = np.full_like(x_arr, a0_val / 2.0)

    for n in range(1, max_terms + 1):
        terms_list.append(n)
        
        bn = b_coeffs[n - 1]
        an = a_coeffs[n - 1]
        
        y_sine_cum += bn * np.sin(n * np.pi * t_arr / L_float)
        y_cos_cum += an * np.cos(n * np.pi * t_arr / L_float)

        s_mae = float(np.mean(np.abs(y_true - y_sine_cum)))
        s_rmse = float(np.sqrt(np.mean((y_true - y_sine_cum) ** 2)))
        c_mae = float(np.mean(np.abs(y_true - y_cos_cum)))
        c_rmse = float(np.sqrt(np.mean((y_true - y_cos_cum) ** 2)))

        sine_mae_list.append(round(s_mae, 6))
        sine_rmse_list.append(round(s_rmse, 6))
        cos_mae_list.append(round(c_mae, 6))
        cos_rmse_list.append(round(c_rmse, 6))

    return {
        'success': True,
        'terms': terms_list,
        'sine_mae': sine_mae_list,
        'sine_rmse': sine_rmse_list,
        'cosine_mae': cos_mae_list,
        'cosine_rmse': cos_rmse_list
    }
