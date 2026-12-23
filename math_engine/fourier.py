r"""
Fourier Calculation Engine
==========================
Handles symbolic and numerical evaluation of Half-Range Fourier Sine and Cosine Series.
Includes shifted coordinate transformation t = x - a, interval length L = b - a,
safe expression parsing with SymPy, exact integration with SciPy quad fallback,
step-by-step mathematical tutor generation, and harmonic reconstruction.
"""

import numpy as np
import sympy as sp
from scipy import integrate
import math

# Safe symbols and functions whitelist for SymPy expression parsing
SAFE_SYMBOLS = {
    'x': sp.Symbol('x', real=True),
    't': sp.Symbol('t', real=True),
    'pi': sp.pi,
    'E': sp.E,
    'e': sp.E,
    'sin': sp.sin,
    'cos': sp.cos,
    'tan': sp.tan,
    'exp': sp.exp,
    'log': sp.log,
    'ln': sp.log,
    'sqrt': sp.sqrt,
    'Abs': sp.Abs,
    'abs': sp.Abs,
    'Heaviside': sp.Heaviside,
    'Piecewise': sp.Piecewise,
    'sinh': sp.sinh,
    'cosh': sp.cosh,
    'tanh': sp.tanh
}

PREDEFINED_FUNCTIONS = {
    'f(x) = x': {'expr': 'x', 'a': 0.0, 'b': math.pi, 'name': 'Linear Function f(x) = x'},
    'f(x) = x²': {'expr': 'x**2', 'a': 0.0, 'b': math.pi, 'name': 'Quadratic Function f(x) = x²'},
    'f(x) = sin(x)': {'expr': 'sin(x)', 'a': 0.0, 'b': math.pi, 'name': 'Sine Function f(x) = sin(x)'},
    'f(x) = cos(x)': {'expr': 'cos(x)', 'a': 0.0, 'b': math.pi, 'name': 'Cosine Function f(x) = cos(x)'},
    'Square wave': {'expr': 'Piecewise((1, x < 0.5 * (a + b)), (-1, True))', 'a': 0.0, 'b': 2.0, 'name': 'Square Wave'},
    'Triangular wave': {'expr': 'Piecewise((2*(x-a)/(b-a), x < a + 0.5*(b-a)), (2*(1 - (x-a)/(b-a)), True))', 'a': 0.0, 'b': 2.0, 'name': 'Triangular Wave'},
    'Sawtooth wave': {'expr': '(x - a) / (b - a)', 'a': 0.0, 'b': 2.0, 'name': 'Sawtooth Wave'},
    'x*(pi-x)': {'expr': 'x*(pi - x)', 'a': 0.0, 'b': math.pi, 'name': 'Parabolic Arch f(x) = x(π - x)'},
    'exp(-x)': {'expr': 'exp(-x)', 'a': 0.0, 'b': 2.0, 'name': 'Exponential Decay f(x) = e^(-x)'}
}

def clean_expression_string(expr_str: str) -> str:
    """Preprocess expression string to convert human shorthand into SymPy syntax."""
    s = str(expr_str).strip()
    s = s.replace('^', '**')
    s = s.replace('π', 'pi')
    return s

def to_sympy_limit(val):
    """
    Converts limit to exact SymPy representation (e.g. pi, rational, integer)
    while also returning the floating-point value.
    """
    if isinstance(val, (int, sp.Integer)):
        return sp.Integer(val), float(val)
    if isinstance(val, sp.Basic):
        return val, float(val.evalf())
    if isinstance(val, str):
        cleaned = clean_expression_string(val)
        if cleaned in SAFE_SYMBOLS:
            sym_v = SAFE_SYMBOLS[cleaned]
            return sym_v, float(sym_v.evalf())
        try:
            parsed = sp.parsing.sympy_parser.parse_expr(cleaned, local_dict=dict(SAFE_SYMBOLS))
            return parsed, float(parsed.evalf())
        except Exception:
            fval = float(val)
            return sp.Float(fval), fval
    fval = float(val)
    # Check if close to integer
    if abs(fval - round(fval)) < 1e-9:
        return sp.Integer(round(fval)), fval
    # Check if close to multiple or fraction of pi
    for k in [-4, -3, -2, -1, 1, 2, 3, 4]:
        if abs(fval - k * math.pi) < 1e-7:
            return k * sp.pi, fval
        for d in [2, 3, 4, 6]:
            if abs(fval - (k * math.pi / d)) < 1e-7:
                return sp.Rational(k, d) * sp.pi, fval
    return sp.Float(fval), fval

def parse_math_expression(expr_str: str, a=0.0, b=1.0):
    """
    Safely parse user mathematical expression using SymPy.
    Supports predefined presets as well as custom strings.
    Returns: (sympy_expr, error_message)
    """
    if not expr_str or not str(expr_str).strip():
        return None, "Function expression cannot be empty."

    raw = str(expr_str).strip()
    
    # Check if user selected predefined shorthand
    if raw in PREDEFINED_FUNCTIONS:
        raw_expr = PREDEFINED_FUNCTIONS[raw]['expr']
    else:
        raw_expr = clean_expression_string(raw)

    a_sym, a_float = to_sympy_limit(a)
    b_sym, b_float = to_sympy_limit(b)
    L_sym = b_sym - a_sym

    x = SAFE_SYMBOLS['x']
    local_dict = dict(SAFE_SYMBOLS)
    local_dict['a'] = a_sym
    local_dict['b'] = b_sym
    local_dict['L'] = L_sym

    try:
        transformations = (
            sp.parsing.sympy_parser.standard_transformations +
            (sp.parsing.sympy_parser.implicit_multiplication_application,)
        )
        parsed = sp.parsing.sympy_parser.parse_expr(
            raw_expr,
            local_dict=local_dict,
            transformations=transformations,
            evaluate=True
        )

        # Ensure no disallowed free symbols exist (only x allowed)
        allowed_symbols = {x}
        free = parsed.free_symbols
        disallowed = [s.name for s in free if s not in allowed_symbols]
        if disallowed:
            return None, f"Disallowed variables found: {', '.join(disallowed)}. Only variable 'x' is supported."

        return parsed, None
    except Exception as e:
        return None, f"Invalid mathematical expression: {str(e)}"

def evaluate_function_grid(expr, a, b, num_points: int = 500):
    """
    Evaluates SymPy expression on a uniform 1D grid over [a, b].
    Handles singularities and discontinuities gracefully.
    Returns: (x_vals, y_vals) as Python lists of floats.
    """
    _, a_float = to_sympy_limit(a)
    _, b_float = to_sympy_limit(b)
    x = SAFE_SYMBOLS['x']
    x_vals = np.linspace(a_float, b_float, num_points)
    
    # Fast path: lambdify
    try:
        f_num = sp.lambdify(x, expr, modules=['numpy', {'Heaviside': lambda val: np.heaviside(val, 0.5)}])
        y_raw = f_num(x_vals)
        if np.isscalar(y_raw):
            y_vals = np.full_like(x_vals, float(y_raw))
        else:
            y_vals = np.asarray(y_raw, dtype=float)
            y_vals = np.nan_to_num(y_vals, nan=0.0, posinf=1e6, neginf=-1e6)
        return x_vals.tolist(), y_vals.tolist()
    except Exception:
        y_list = []
        for xv in x_vals:
            try:
                val = float(expr.evalf(subs={x: xv}))
                if math.isnan(val) or math.isinf(val):
                    val = 0.0
            except Exception:
                val = 0.0
            y_list.append(val)
        return x_vals.tolist(), y_list

def get_shifted_function(expr, a, b):
    """
    Transforms f(x) on [a, b] into g(t) on [0, L] where L = b - a and t = x - a.
    Returns: (g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float)
    """
    x = SAFE_SYMBOLS['x']
    t = sp.Symbol('t', real=True)
    a_sym, a_float = to_sympy_limit(a)
    b_sym, b_float = to_sympy_limit(b)
    L_sym = b_sym - a_sym
    L_float = float(b_float - a_float)
    if L_float <= 0:
        raise ValueError("Upper limit 'b' must be strictly greater than lower limit 'a'.")
    
    # Substitute x = a_sym + t
    g_t = expr.subs(x, a_sym + t)
    return g_t, L_sym, L_float, t, a_sym, a_float, b_sym, b_float

def calculate_sine_coefficient(g_t, L_sym, L_float: float, t_sym, n: int):
    """
    Calculates b_n = (2/L) * ∫_0^L g(t) * sin(n*pi*t/L) dt.
    Attempts symbolic integration first; falls back to SciPy quad.
    Returns: (numerical_val, latex_str, is_symbolic)
    """
    basis = sp.sin(sp.simplify(n * sp.pi * t_sym / L_sym))
    integrand = g_t * basis
    factor = 2.0 / L_float

    # 1. Try symbolic integration
    try:
        sym_int = sp.integrate(integrand, (t_sym, 0, L_sym))
        if not sym_int.has(sp.Integral):
            exact_expr = sp.simplify((2 / L_sym) * sym_int)
            num_val = float(exact_expr.evalf())
            if abs(num_val) < 1e-12:
                num_val = 0.0
            latex_repr = sp.latex(exact_expr)
            return num_val, latex_repr, True
    except Exception:
        pass

    # 2. Numerical fallback with SciPy quad
    try:
        f_num = sp.lambdify(t_sym, integrand, modules=['numpy', 'math'])
        val, _ = integrate.quad(f_num, 0, L_float, limit=150)
        num_val = float(factor * val)
        if abs(num_val) < 1e-12:
            num_val = 0.0
        return num_val, f"{num_val:.6f}", False
    except Exception:
        t_arr = np.linspace(0, L_float, 1000)
        y_arr = [float(integrand.evalf(subs={t_sym: tv})) for tv in t_arr]
        trapz_func = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
        val = trapz_func(y_arr, t_arr)
        num_val = float(factor * val)
        if abs(num_val) < 1e-12:
            num_val = 0.0
        return num_val, f"{num_val:.6f}", False

def calculate_cosine_coefficient_a0(g_t, L_sym, L_float: float, t_sym):
    """
    Calculates a_0 = (2/L) * ∫_0^L g(t) dt.
    Returns: (numerical_val, latex_str, is_symbolic)
    """
    factor = 2.0 / L_float
    # Symbolic
    try:
        sym_int = sp.integrate(g_t, (t_sym, 0, L_sym))
        if not sym_int.has(sp.Integral):
            exact_expr = sp.simplify((2 / L_sym) * sym_int)
            num_val = float(exact_expr.evalf())
            if abs(num_val) < 1e-12:
                num_val = 0.0
            return num_val, sp.latex(exact_expr), True
    except Exception:
        pass

    # Numerical
    try:
        f_num = sp.lambdify(t_sym, g_t, modules=['numpy', 'math'])
        val, _ = integrate.quad(f_num, 0, L_float, limit=150)
        num_val = float(factor * val)
        if abs(num_val) < 1e-12:
            num_val = 0.0
        return num_val, f"{num_val:.6f}", False
    except Exception:
        t_arr = np.linspace(0, L_float, 1000)
        y_arr = [float(g_t.evalf(subs={t_sym: tv})) for tv in t_arr]
        trapz_func = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
        val = trapz_func(y_arr, t_arr)
        num_val = float(factor * val)
        if abs(num_val) < 1e-12:
            num_val = 0.0
        return num_val, f"{num_val:.6f}", False

def calculate_cosine_coefficient_an(g_t, L_sym, L_float: float, t_sym, n: int):
    """
    Calculates a_n = (2/L) * ∫_0^L g(t) * cos(n*pi*t/L) dt.
    Returns: (numerical_val, latex_str, is_symbolic)
    """
    basis = sp.cos(sp.simplify(n * sp.pi * t_sym / L_sym))
    integrand = g_t * basis
    factor = 2.0 / L_float

    # Symbolic
    try:
        sym_int = sp.integrate(integrand, (t_sym, 0, L_sym))
        if not sym_int.has(sp.Integral):
            exact_expr = sp.simplify((2 / L_sym) * sym_int)
            num_val = float(exact_expr.evalf())
            if abs(num_val) < 1e-12:
                num_val = 0.0
            return num_val, sp.latex(exact_expr), True
    except Exception:
        pass

    # Numerical
    try:
        f_num = sp.lambdify(t_sym, integrand, modules=['numpy', 'math'])
        val, _ = integrate.quad(f_num, 0, L_float, limit=150)
        num_val = float(factor * val)
        if abs(num_val) < 1e-12:
            num_val = 0.0
        return num_val, f"{num_val:.6f}", False
    except Exception:
        t_arr = np.linspace(0, L_float, 1000)
        y_arr = [float(integrand.evalf(subs={t_sym: tv})) for tv in t_arr]
        trapz_func = np.trapezoid if hasattr(np, 'trapezoid') else np.trapz
        val = trapz_func(y_arr, t_arr)
        num_val = float(factor * val)
        if abs(num_val) < 1e-12:
            num_val = 0.0
        return num_val, f"{num_val:.6f}", False

def reconstruct_sine_series(x_vals, b_coeffs, a: float, L: float):
    """
    Reconstructs S_N(x) = ∑_{n=1}^N b_n * sin(n*pi*(x - a)/L)
    """
    x_arr = np.asarray(x_vals)
    t_arr = x_arr - a
    y_rec = np.zeros_like(x_arr)
    for n, bn in enumerate(b_coeffs, start=1):
        if bn != 0.0:
            y_rec += bn * np.sin(n * np.pi * t_arr / L)
    return y_rec.tolist()

def reconstruct_cosine_series(x_vals, a0: float, a_coeffs, a: float, L: float):
    """
    Reconstructs C_N(x) = a0/2 + ∑_{n=1}^N a_n * cos(n*pi*(x - a)/L)
    """
    x_arr = np.asarray(x_vals)
    t_arr = x_arr - a
    y_rec = np.full_like(x_arr, a0 / 2.0)
    for n, an in enumerate(a_coeffs, start=1):
        if an != 0.0:
            y_rec += an * np.cos(n * np.pi * t_arr / L)
    return y_rec.tolist()

def build_series_latex(series_type: str, a0: float, coeffs: list, a: float, L: float, max_terms_show: int = 5):
    """
    Formats the expanded Fourier series as a clean KaTeX/LaTeX string.
    """
    terms = []
    if series_type == 'cosine':
        a0_half = a0 / 2.0
        if abs(a0_half) > 1e-12:
            terms.append(f"{a0_half:.4g}")
        for n, c in enumerate(coeffs[:max_terms_show], start=1):
            if abs(c) > 1e-12:
                sign = " + " if c > 0 and len(terms) > 0 else (" - " if c < 0 and len(terms) > 0 else ("-" if c < 0 else ""))
                abs_c = abs(c)
                coeff_str = "" if abs(abs_c - 1.0) < 1e-6 else f"{abs_c:.4g}"
                arg_str = f"\\frac{{{n}\\pi (x - {a:.2g})}}{{{L:.2g}}}" if a != 0 else f"\\frac{{{n}\\pi x}}{{{L:.2g}}}"
                terms.append(f"{sign}{coeff_str}\\cos\\left({arg_str}\\right)")
        if len(coeffs) > max_terms_show:
            terms.append(" + \\dots")
        if not terms:
            return "C_N(x) \\approx 0"
        return "C_N(x) \\approx " + "".join(terms)
    else:
        for n, c in enumerate(coeffs[:max_terms_show], start=1):
            if abs(c) > 1e-12:
                sign = " + " if c > 0 and len(terms) > 0 else (" - " if c < 0 and len(terms) > 0 else ("-" if c < 0 else ""))
                abs_c = abs(c)
                coeff_str = "" if abs(abs_c - 1.0) < 1e-6 else f"{abs_c:.4g}"
                arg_str = f"\\frac{{{n}\\pi (x - {a:.2g})}}{{{L:.2g}}}" if a != 0 else f"\\frac{{{n}\\pi x}}{{{L:.2g}}}"
                terms.append(f"{sign}{coeff_str}\\sin\\left({arg_str}\\right)")
        if len(coeffs) > max_terms_show:
            terms.append(" + \\dots")
        if not terms:
            return "S_N(x) \\approx 0"
        return "S_N(x) \\approx " + "".join(terms)

def build_step_by_step_tutor(series_type: str, expr, expr_display: str, a_float: float, b_float: float,
                             L_float: float, a0: float, coeffs: list, is_symbolic_overall: bool):
    """
    Generates a structured, mathematically accurate 9-step tutorial payload.
    """
    g_desc = f"f({a_float} + t)" if a_float != 0 else "f(t)"
    latex_expr = sp.latex(expr) if hasattr(expr, '__class__') and isinstance(expr, sp.Basic) else expr_display

    tutor_steps = [
        {
            "step": 1,
            "title": "Identify Given Function",
            "content": f"The given mathematical function is $f(x) = {latex_expr}$.",
            "formula": f"f(x) \\quad \\text{{on}} \\quad [{a_float}, {b_float}]"
        },
        {
            "step": 2,
            "title": "Identify the Given Interval",
            "content": f"The problem specifies the domain interval $[a, b] = [{a_float}, {b_float}]$.",
            "formula": f"a = {a_float}, \\quad b = {b_float}"
        },
        {
            "step": 3,
            "title": "Calculate Interval Length and Coordinate Shift",
            "content": f"To apply standard half-range expansion on $[0, L]$, shift the variable using $t = x - a$. The half-range period length is $L = b - a = {L_float:.4g}$. Thus $x = {a_float} + t$ and $g(t) = {g_desc}$ for $0 \\le t \\le {L_float:.4g}$.",
            "formula": f"L = b - a = {b_float} - ({a_float}) = {L_float:.4g}, \\quad t = x - ({a_float}) \\in [0, {L_float:.4g}]"
        }
    ]

    if series_type == 'sine':
        tutor_steps.extend([
            {
                "step": 4,
                "title": "Fourier Sine Coefficient Formula",
                "content": "For a half-range sine series, the odd periodic extension of period $2L$ requires odd harmonics only (all cosine coefficients $a_n = 0$):",
                "formula": "b_n = \\frac{2}{L} \\int_0^L g(t) \\sin\\left(\\frac{n\\pi t}{L}\\right) dt"
            },
            {
                "step": 5,
                "title": "Substitute Shifted Function into Definite Integral",
                "content": f"Substitute $L = {L_float:.4g}$ and $g(t)$ into the integral equation:",
                "formula": f"b_n = \\frac{{2}}{{{L_float:.4g}}} \\int_0^{{{L_float:.4g}}} g(t) \\sin\\left(\\frac{{n\\pi t}}{{{L_float:.4g}}}\\right) dt"
            },
            {
                "step": 6,
                "title": "Evaluate the Integral",
                "content": "Perform symbolic integration using integration by parts or trigonometric identities. " + 
                           ("Symbolic closed-form evaluation completed successfully." if is_symbolic_overall else "High-precision SciPy adaptive Gauss-Kronrod quadrature was utilized due to transcendental or piecewise complexity."),
                "formula": "\\text{Integration Method: } " + ("\\text{Exact Analytical (SymPy)}" if is_symbolic_overall else "\\text{Adaptive Numerical Quadrature (SciPy quad)}")
            },
            {
                "step": 7,
                "title": "Calculated Fourier Sine Coefficients",
                "content": "Computed first 5 coefficients: " + ", ".join([f"$b_{i+1} = {c:.5f}$" for i, c in enumerate(coeffs[:5])]),
                "formula": ", \\quad ".join([f"b_{i+1} = {c:.4g}" for i, c in enumerate(coeffs[:4])])
            },
            {
                "step": 8,
                "title": "Construct the Final Fourier Sine Series",
                "content": "Assemble the harmonics into the half-range sine expansion formula:",
                "formula": f"S_N(x) = \\sum_{{n=1}}^{{N}} b_n \\sin\\left(\\frac{{n\\pi (x - {a_float:.2g})}}{{{L_float:.2g}}}\\right)"
            },
            {
                "step": 9,
                "title": "Dirichlet Boundary Convergence & Extension Properties",
                "content": f"By Dirichlet's theorem, $S_N(x)$ converges to $f(x)$ at all points of continuity. At jump discontinuities, it converges to $[f(x^+) + f(x^-)]/2$. At the endpoints $x = {a_float}$ and $x = {b_float}$, $S_N(x) = 0$ due to the odd reflection $g(-t) = -g(t)$ having an odd periodic repetition of period $2L = {2*L_float:.4g}$.",
                "formula": f"\\text{{Periodic Period: }} 2L = {2*L_float:.4g}, \\quad S_N({a_float}) = 0, \\quad S_N({b_float}) = 0"
            }
        ])
    else:
        # Cosine series
        tutor_steps.extend([
            {
                "step": 4,
                "title": "Fourier Cosine Coefficient Formulas",
                "content": "For a half-range cosine series, the even periodic extension of period $2L$ eliminates all sine harmonics ($b_n = 0$), retaining the DC average $a_0/2$ and cosine harmonics $a_n$:",
                "formula": "a_0 = \\frac{2}{L} \\int_0^L g(t) dt, \\quad a_n = \\frac{2}{L} \\int_0^L g(t) \\cos\\left(\\frac{n\\pi t}{L}\\right) dt"
            },
            {
                "step": 5,
                "title": "Substitute Shifted Function into Definite Integrals",
                "content": f"Substitute $L = {L_float:.4g}$ and $g(t)$ into $a_0$ and $a_n$:",
                "formula": f"a_0 = \\frac{{2}}{{{L_float:.4g}}} \\int_0^{{{L_float:.4g}}} g(t) dt, \\quad a_n = \\frac{{2}}{{{L_float:.4g}}} \\int_0^{{{L_float:.4g}}} g(t) \\cos\\left(\\frac{{n\\pi t}}{{{L_float:.4g}}}\\right) dt"
            },
            {
                "step": 6,
                "title": "Evaluate the Integrals",
                "content": f"Computed DC coefficient $a_0 = {a0:.5f}$ ($a_0/2 = {a0/2.0:.5f}$). " + 
                           ("Symbolic closed-form integration completed successfully." if is_symbolic_overall else "High-precision SciPy adaptive Gauss-Kronrod quadrature was utilized."),
                "formula": f"a_0 = {a0:.4g}, \\quad \\frac{{a_0}}{{2}} = {a0/2.0:.4g}"
            },
            {
                "step": 7,
                "title": "Calculated Fourier Cosine Coefficients",
                "content": "Computed first 5 coefficients: " + ", ".join([f"$a_{i+1} = {c:.5f}$" for i, c in enumerate(coeffs[:5])]),
                "formula": ", \\quad ".join([f"a_{i+1} = {c:.4g}" for i, c in enumerate(coeffs[:4])])
            },
            {
                "step": 8,
                "title": "Construct the Final Fourier Cosine Series",
                "content": "Assemble the DC bias and cosine harmonics into the expansion formula:",
                "formula": f"C_N(x) = \\frac{{a_0}}{{2}} + \\sum_{{n=1}}^{{N}} a_n \\cos\\left(\\frac{{n\\pi (x - {a_float:.2g})}}{{{L_float:.2g}}}\\right)"
            },
            {
                "step": 9,
                "title": "Dirichlet Boundary Convergence & Extension Properties",
                "content": f"By Dirichlet's theorem, $C_N(x)$ converges to $f(x)$ on continuity intervals. At the boundaries $x = {a_float}$ and $x = {b_float}$, $C_N(x)$ approaches $g(0^+)$ and $g(L^-)$ respectively without forced zeroes, because the even extension $g(-t) = g(t)$ creates a continuous mirror reflection with period $2L = {2*L_float:.4g}$.",
                "formula": f"\\text{{Periodic Period: }} 2L = {2*L_float:.4g}, \\quad C_N({a_float}) \\to g(0), \\quad C_N({b_float}) \\to g(L)"
            }
        ])
    return tutor_steps

def calculate_sine_series(expr_str: str, a=0.0, b=math.pi, num_terms: int = 10, num_grid_points: int = 500):
    """
    Main entry point for calculating the Half-Range Sine Series.
    """
    num_terms = max(1, min(50, int(num_terms)))
    expr, err = parse_math_expression(expr_str, a, b)
    if err:
        return {'success': False, 'error': err}

    try:
        g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float = get_shifted_function(expr, a, b)
    except Exception as e:
        return {'success': False, 'error': str(e)}

    x_vals, y_orig = evaluate_function_grid(expr, a_float, b_float, num_points=num_grid_points)

    b_coeffs = []
    coeff_details = []
    all_symbolic = True

    for n in range(1, num_terms + 1):
        num_val, latex_str, is_sym = calculate_sine_coefficient(g_t, L_sym, L_float, t_sym, n)
        b_coeffs.append(num_val)
        coeff_details.append({
            'n': n,
            'name': f"b_{{{n}}}",
            'value': round(num_val, 6),
            'latex': latex_str,
            'is_symbolic': is_sym
        })
        if not is_sym:
            all_symbolic = False

    y_approx = reconstruct_sine_series(x_vals, b_coeffs, a_float, L_float)

    # Compute individual harmonics for visualization (first 5)
    harmonics = []
    x_arr = np.asarray(x_vals)
    t_arr = x_arr - a_float
    for n in range(1, min(6, num_terms + 1)):
        bn = b_coeffs[n - 1]
        y_harm = (bn * np.sin(n * np.pi * t_arr / L_float)).tolist()
        harmonics.append({
            'n': n,
            'name': f"Harmonic {n} (n={n})",
            'y': y_harm,
            'coeff': round(bn, 6)
        })

    series_latex = build_series_latex('sine', 0.0, b_coeffs, a_float, L_float)
    tutor = build_step_by_step_tutor('sine', expr, expr_str, a_float, b_float, L_float, 0.0, b_coeffs, all_symbolic)

    return {
        'success': True,
        'type': 'sine',
        'expression': expr_str,
        'a': a_float,
        'b': b_float,
        'L': L_float,
        'period_2L': 2.0 * L_float,
        'num_terms': num_terms,
        'x': x_vals,
        'y_original': y_orig,
        'y_approx': y_approx,
        'coefficients': coeff_details,
        'harmonics': harmonics,
        'series_latex': series_latex,
        'tutor_steps': tutor
    }

def calculate_cosine_series(expr_str: str, a=0.0, b=math.pi, num_terms: int = 10, num_grid_points: int = 500):
    """
    Main entry point for calculating the Half-Range Cosine Series.
    """
    num_terms = max(1, min(50, int(num_terms)))
    expr, err = parse_math_expression(expr_str, a, b)
    if err:
        return {'success': False, 'error': err}

    try:
        g_t, L_sym, L_float, t_sym, a_sym, a_float, b_sym, b_float = get_shifted_function(expr, a, b)
    except Exception as e:
        return {'success': False, 'error': str(e)}

    x_vals, y_orig = evaluate_function_grid(expr, a_float, b_float, num_points=num_grid_points)

    # Compute a0
    a0_val, a0_latex, a0_sym = calculate_cosine_coefficient_a0(g_t, L_sym, L_float, t_sym)

    a_coeffs = []
    coeff_details = [{
        'n': 0,
        'name': "a_0",
        'value': round(a0_val, 6),
        'latex': a0_latex,
        'is_symbolic': a0_sym
    }]
    all_symbolic = a0_sym

    for n in range(1, num_terms + 1):
        num_val, latex_str, is_sym = calculate_cosine_coefficient_an(g_t, L_sym, L_float, t_sym, n)
        a_coeffs.append(num_val)
        coeff_details.append({
            'n': n,
            'name': f"a_{{{n}}}",
            'value': round(num_val, 6),
            'latex': latex_str,
            'is_symbolic': is_sym
        })
        if not is_sym:
            all_symbolic = False

    y_approx = reconstruct_cosine_series(x_vals, a0_val, a_coeffs, a_float, L_float)

    harmonics = []
    x_arr = np.asarray(x_vals)
    t_arr = x_arr - a_float
    harmonics.append({
        'n': 0,
        'name': "DC Component (a0/2)",
        'y': [round(a0_val / 2.0, 6)] * len(x_vals),
        'coeff': round(a0_val / 2.0, 6)
    })
    for n in range(1, min(6, num_terms + 1)):
        an = a_coeffs[n - 1]
        y_harm = (an * np.cos(n * np.pi * t_arr / L_float)).tolist()
        harmonics.append({
            'n': n,
            'name': f"Harmonic {n} (n={n})",
            'y': y_harm,
            'coeff': round(an, 6)
        })

    series_latex = build_series_latex('cosine', a0_val, a_coeffs, a_float, L_float)
    tutor = build_step_by_step_tutor('cosine', expr, expr_str, a_float, b_float, L_float, a0_val, a_coeffs, all_symbolic)

    return {
        'success': True,
        'type': 'cosine',
        'expression': expr_str,
        'a': a_float,
        'b': b_float,
        'L': L_float,
        'period_2L': 2.0 * L_float,
        'num_terms': num_terms,
        'a0': round(a0_val, 6),
        'x': x_vals,
        'y_original': y_orig,
        'y_approx': y_approx,
        'coefficients': coeff_details,
        'harmonics': harmonics,
        'series_latex': series_latex,
        'tutor_steps': tutor
    }

def calculate_both_series(expr_str: str, a=0.0, b=math.pi, num_terms: int = 10, num_grid_points: int = 500):
    """
    Computes both Sine and Cosine series simultaneously for comparative display.
    """
    sine_res = calculate_sine_series(expr_str, a, b, num_terms, num_grid_points)
    if not sine_res.get('success'):
        return sine_res
    
    cosine_res = calculate_cosine_series(expr_str, a, b, num_terms, num_grid_points)
    if not cosine_res.get('success'):
        return cosine_res

    return {
        'success': True,
        'expression': expr_str,
        'a': sine_res['a'],
        'b': sine_res['b'],
        'L': sine_res['L'],
        'period_2L': sine_res['period_2L'],
        'num_terms': num_terms,
        'x': sine_res['x'],
        'y_original': sine_res['y_original'],
        'sine': {
            'y_approx': sine_res['y_approx'],
            'coefficients': sine_res['coefficients'],
            'harmonics': sine_res['harmonics'],
            'series_latex': sine_res['series_latex'],
            'tutor_steps': sine_res['tutor_steps']
        },
        'cosine': {
            'a0': cosine_res['a0'],
            'y_approx': cosine_res['y_approx'],
            'coefficients': cosine_res['coefficients'],
            'harmonics': cosine_res['harmonics'],
            'series_latex': cosine_res['series_latex'],
            'tutor_steps': cosine_res['tutor_steps']
        }
    }
