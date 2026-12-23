"""
FourierLab Mathematical Engine
==============================
Contains modules for:
- Symbolic and numerical Fourier Sine and Cosine series computation
- Half-range odd and even periodic extensions
- Advanced error analysis (MAE, RMSE, convergence profiles)
- Real-world discrete signal processing and CSV import
"""

from .fourier import (
    parse_math_expression,
    calculate_sine_series,
    calculate_cosine_series,
    calculate_both_series,
    evaluate_function_grid
)
from .extensions import compute_extensions
from .error_analysis import compute_error_analysis, compute_error_vs_terms
from .signal_processing import process_signal_data, generate_waveform_data

__all__ = [
    'parse_math_expression',
    'calculate_sine_series',
    'calculate_cosine_series',
    'calculate_both_series',
    'evaluate_function_grid',
    'compute_extensions',
    'compute_error_analysis',
    'compute_error_vs_terms',
    'process_signal_data',
    'generate_waveform_data'
]
