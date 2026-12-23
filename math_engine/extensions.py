"""
Odd & Even Extension Engine
===========================
Computes and visualizes half-range odd and even periodic extensions.
Demonstrates why:
- Half-range Sine series converges to the Odd Periodic Extension of period 2L.
- Half-range Cosine series converges to the Even Periodic Extension of period 2L.
"""

import numpy as np
import sympy as sp
from .fourier import (
    parse_math_expression,
    get_shifted_function,
    calculate_sine_coefficient,
    calculate_cosine_coefficient_a0,
    calculate_cosine_coefficient_an
)

def compute_extensions(expr_str: str, a=0.0, b=2.0, num_periods: int = 2, num_terms: int = 15):
    """
    Computes original function, odd extension, even extension,
    periodic repetitions across [-num_periods*L, num_periods*L],
    and the corresponding Fourier Sine / Cosine series evaluations.
    """
    expr, err = parse_math_expression(expr_str, a, b)
    if err:
        return {'success': False, 'error': err}

    try:
        g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float = get_shifted_function(expr, a, b)
    except Exception as e:
        return {'success': False, 'error': str(e)}

    # 1. Base grid on [0, L] with 250 points
    t_base = np.linspace(0, L_float, 250)
    # Evaluate g(t) numerically
    f_num = sp.lambdify(t_sym, g_t, modules=['numpy', 'math'])
    try:
        g_base = f_num(t_base)
        if np.isscalar(g_base):
            g_base = np.full_like(t_base, float(g_base))
        else:
            g_base = np.nan_to_num(np.asarray(g_base, dtype=float), nan=0.0)
    except Exception:
        g_base = np.array([float(g_t.evalf(subs={t_sym: tv})) for tv in t_base])

    # 2. Reflected intervals [-L, 0]
    t_neg = -t_base[::-1] # from -L to 0
    g_reflected_even = g_base[::-1] # g(-t) = g(t)
    g_reflected_odd = -g_base[::-1] # g(-t) = -g(t)

    # 3. Fundamental period [-L, L]
    t_fund = np.concatenate([t_neg[:-1], t_base])
    g_even_fund = np.concatenate([g_reflected_even[:-1], g_base])
    g_odd_fund = np.concatenate([g_reflected_odd[:-1], g_base])
    mid_idx = len(t_neg) - 1
    g_odd_fund[mid_idx] = 0.0

    # 4. Multi-period extension across [-num_periods*L, num_periods*L]
    num_periods = max(1, min(3, int(num_periods)))
    t_extended = np.linspace(-num_periods * L_float, num_periods * L_float, 1000)
    
    # Periodic mapping function: map t to fundamental interval [-L, L)
    t_mapped = ((t_extended + L_float) % (2.0 * L_float)) - L_float

    # Interpolate from fundamental period
    y_odd_extended = np.interp(t_mapped, t_fund, g_odd_fund)
    y_even_extended = np.interp(t_mapped, t_fund, g_even_fund)

    # Compute Fourier coefficients up to num_terms
    b_coeffs = []
    a_coeffs = []
    a0_val, _, _ = calculate_cosine_coefficient_a0(g_t, L_sym, L_float, t_sym)
    for n in range(1, num_terms + 1):
        bn, _, _ = calculate_sine_coefficient(g_t, L_sym, L_float, t_sym, n)
        an, _, _ = calculate_cosine_coefficient_an(g_t, L_sym, L_float, t_sym, n)
        b_coeffs.append(bn)
        a_coeffs.append(an)

    # Reconstruct Sine & Cosine series on t_extended
    y_sine_recon = np.zeros_like(t_extended)
    for n, bn in enumerate(b_coeffs, start=1):
        if bn != 0.0:
            y_sine_recon += bn * np.sin(n * np.pi * t_extended / L_float)

    y_cosine_recon = np.full_like(t_extended, a0_val / 2.0)
    for n, an in enumerate(a_coeffs, start=1):
        if an != 0.0:
            y_cosine_recon += an * np.cos(n * np.pi * t_extended / L_float)

    # Map t to original x coordinate x = a + t
    x_orig = (a_float + t_base).tolist()
    x_extended = (a_float + t_extended).tolist()

    return {
        'success': True,
        'expression': expr_str,
        'a': a_float,
        'b': b_float,
        'L': L_float,
        'period_2L': 2.0 * L_float,
        'num_periods': num_periods,
        'num_terms': num_terms,
        # Base original on [0, L]
        't_base': t_base.tolist(),
        'x_orig': x_orig,
        'g_base': g_base.tolist(),
        # Fundamental extended [-L, L]
        't_fund': t_fund.tolist(),
        'g_even_fund': g_even_fund.tolist(),
        'g_odd_fund': g_odd_fund.tolist(),
        # Multi-period [-num_periods*L, num_periods*L]
        't_extended': t_extended.tolist(),
        'x_extended': x_extended,
        'y_odd_extended': y_odd_extended.tolist(),
        'y_even_extended': y_even_extended.tolist(),
        'y_sine_recon': y_sine_recon.tolist(),
        'y_cosine_recon': y_cosine_recon.tolist(),
        'pedagogical_insights': {
            'odd_extension': f"The odd extension defines g(-t) = -g(t) for -L ≤ t < 0. Its periodic repetition has fundamental period 2L = {2*L_float:.4g}. Because it is an odd function, its Fourier expansion contains ONLY sine terms (all a_n = 0). It is inherently 0 at t = 0, ±L, ±2L.",
            'even_extension': f"The even extension defines g(-t) = g(t) for -L ≤ t < 0. Its periodic repetition has fundamental period 2L = {2*L_float:.4g}. Because it is an even function, its Fourier expansion contains ONLY cosine terms (all b_n = 0). It smoothly mirrors at t = 0 and ±L without forcing zero values.",
            'periodicity': f"Both expansions naturally extend outside [{a_float:.2g}, {b_float:.2g}] with period 2L = {2*L_float:.4g}. Inside the interval [{a_float:.2g}, {b_float:.2g}], both approximations converge to the exact same function f(x)!"
        }
    }
