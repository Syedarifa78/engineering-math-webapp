# FourierLab: Interactive Half-Range Fourier Series Analysis Platform

**Engineering Mathematics Project**  
**Academic Title:** *Approximation of Periodic Functions Using Half-Range Sine and Cosine Series*  
**Application Name:** **FourierLab**

---

## 1. Project Introduction

**FourierLab** is a full-stack, real-time interactive mathematical experimentation platform engineered for students, educators, and researchers in engineering mathematics, electrical engineering, and computer science. 

The platform enables users to enter arbitrary continuous or piecewise functions, calculate exact and numerical half-range Fourier Sine and Cosine series on arbitrary domain intervals $[a, b]$, visualize live harmonic reconstruction step-by-step, inspect odd and even periodic extensions of period $2L$, analyze the Wilbraham-Gibbs overshoot phenomenon at jump discontinuities, evaluate quantitative approximation errors (MAE, RMSE), and synthesize or upload sampled real-world discrete signals.

---

## 2. Project Objectives

1. **Rigorous Mathematical Computation:**
   - Implement the affine shifted coordinate transformation $t = x - a$ for arbitrary domain intervals $[a, b]$ where $L = b - a$.
   - Compute Fourier coefficients dynamically using symbolic integration via **SymPy** with high-precision adaptive Gauss-Kronrod quadrature fallback via **SciPy**.
2. **Interactive Visual Education:**
   - Provide an educational step-by-step mathematical tutor illustrating limits substitution and integration methods.
   - Animate the progressive harmonic reconstruction of functions from $n=1$ to $N$.
   - Display the odd reflection $g(-t) = -g(t)$ and even reflection $g(-t) = g(t)$ and their $2L$-periodic repetitions.
3. **Rigorous Discontinuity & Error Quantification:**
   - Demonstrate the Gibbs phenomenon overshoot ($\approx 8.95\%$) and non-vanishing behavior at jump discontinuities.
   - Calculate Mean Absolute Error (MAE) and Root Mean Square Error (RMSE), comparing convergence rates of Sine vs. Cosine expansions.
4. **Real-World Signal Processing:**
   - Synthesize standard periodic waveforms (Sine, Square, Triangle, Sawtooth, ECG cardiac pulse).
   - Support uploading single-period CSV signals with discrete numerical quadrature approximation.

---

## 3. Technology Stack

- **Backend:** Python 3.13+, Flask
- **Mathematical Computation:** NumPy, SymPy, SciPy, Pandas
- **Interactive Visualization:** Plotly.js (v2.35+)
- **Mathematical Typography:** KaTeX (v0.16+)
- **Frontend Architecture:** HTML5, CSS3 (Modern Blue-and-White Academic Theme), Modern Modular JavaScript
- **Icons & Styling:** Lucide Icons, Google Fonts (Inter, JetBrains Mono)

---

## 4. Key Mathematical Formulas

### Interval Length and Coordinate Transformation
For a function $f(x)$ defined on $[a, b]$:
$$L = b - a, \quad t = x - a \implies x = a + t, \quad g(t) = f(a + t) \quad \text{for } 0 \le t \le L$$

### Half-Range Sine Series
Odd periodic extension of period $2L$ ($g(-t) = -g(t)$):
$$b_n = \frac{2}{L} \int_0^L g(t) \sin\left(\frac{n\pi t}{L}\right) dt$$
$$S_N(x) = \sum_{n=1}^N b_n \sin\left(\frac{n\pi(x - a)}{L}\right)$$
*Properties:* $S_N(a) = 0$ and $S_N(b) = 0$. Converges to $\frac{f(x^+) + f(x^-)}{2}$ at jump discontinuities.

### Half-Range Cosine Series
Even periodic extension of period $2L$ ($g(-t) = g(t)$):
$$a_0 = \frac{2}{L} \int_0^L g(t) dt, \quad a_n = \frac{2}{L} \int_0^L g(t) \cos\left(\frac{n\pi t}{L}\right) dt$$
$$C_N(x) = \frac{a_0}{2} + \sum_{n=1}^N a_n \cos\left(\frac{n\pi(x - a)}{L}\right)$$
*Properties:* Smooth boundary reflections without forced zeroes at endpoints.

### Error Metrics
$$\text{MAE} = \frac{1}{M} \sum_{i=1}^M |f(x_i) - \text{approx}(x_i)|$$
$$\text{RMSE} = \sqrt{\frac{1}{M} \sum_{i=1}^M (f(x_i) - \text{approx}(x_i))^2}$$

### Gibbs Phenomenon Overshoot
$$\lim_{N \to \infty} \text{Overshoot Peak} = \frac{\text{Si}(\pi)}{\pi} - \frac{1}{2} \approx 0.089490 \quad (8.95\%)$$

---

## 5. Folder Structure

```
FourierLab/
│
├── app.py                      # Flask REST API and route handlers
├── requirements.txt            # Python dependencies
├── README.md                   # Complete academic documentation
│
├── math_engine/                # Core Mathematical Engine
│   ├── __init__.py             # Engine initialization
│   ├── fourier.py              # Half-range Sine/Cosine calculations & tutor
│   ├── extensions.py           # Odd/Even extension generator
│   ├── error_analysis.py       # MAE, RMSE and convergence curves
│   └── signal_processing.py    # Synthetic wave generator & CSV parser
│
├── templates/
│   └── index.html              # Responsive 9-section dashboard
│
├── static/
│   ├── css/
│   │   └── style.css           # Blue-and-white theme & typography
│   │
│   ├── js/
│   │   ├── main.js             # Router, API communication, KaTeX
│   │   ├── graphs.js           # Plotly interactive graphs
│   │   ├── animation.js        # Live harmonic synthesis animation
│   │   └── experiments.js      # Signal experiments & CSV uploader
│   │
│   └── assets/
│       ├── sample_cardiac_ecg.csv
│       ├── sample_audio_voice.csv
│       └── sample_square_wave.csv
│
└── tests/
    ├── __init__.py
    ├── test_fourier.py         # Analytical verification (Tests 1, 2, 3, 5, 6)
    ├── test_extensions.py      # Extensions, Gibbs, signal tests (Tests 4, 7, 8)
    └── test_api.py             # Flask REST API endpoints test suite
```

---

## 6. Installation & Setup Instructions

### Prerequisites
- Python 3.10+ (Tested on Python 3.13)
- pip package manager

### 1. Clone or Open the Workspace
```bash
cd c:\Users\LENOVO\Desktop\FourierLab
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Web Application
```bash
python app.py
```

### 4. Open in Web Browser
Open your browser and navigate to:
```
http://127.0.0.1:5000/
```

---

## 7. Automated Test Suite Execution

All analytical calculations and API routes are covered by Python unit tests.

### Run All Unit and Integration Tests:
```bash
python -m unittest discover -s tests -p "test_*.py"
```

### Or Run Specific Test Modules:
```bash
# Test analytical Fourier series formulas (Tests 1, 2, 3, 5, 6)
python tests/test_fourier.py

# Test Extensions, Error Analysis & Signal processing (Tests 4, 7, 8)
python tests/test_extensions.py

# Test Flask REST API endpoints
python tests/test_api.py
```

---

## 8. Verification Matrix (Section 14 Tests)

| Test ID | Function & Interval | Analytical Formula / Expected Result | Test Status |
|---|---|---|---|
| **Test 1** | $f(x) = x$ on $[0, \pi]$ | $b_n = \frac{2}{n}(-1)^{n+1}$; $a_0 = \pi$, $a_n = \frac{2}{\pi n^2}((-1)^n - 1)$ | **PASSED** |
| **Test 2** | $f(x) = x^2$ on $[0, \pi]$ | $a_0 = \frac{2\pi^2}{3} \approx 6.5797$, $a_n = \frac{4(-1)^n}{n^2}$ | **PASSED** |
| **Test 3** | $f(x) = \sin(x)$ on $[0, \pi]$ | $b_1 = 1.0$, $b_n = 0.0$ for all $n \ge 2$ | **PASSED** |
| **Test 4** | Square Wave | Gibbs overshoot $\approx 8.95\%$; RMSE $> 0$ | **PASSED** |
| **Test 5** | $f(x) = x$ on $[-2, 2]$ | Shifted $t = x + 2$, $L = 4$, $a_0 = 0.0$ | **PASSED** |
| **Test 6** | Invalid expressions | Syntax errors & disallowed symbols rejected safely | **PASSED** |
| **Test 7** | Term count changes | RMSE strictly decreases with $N$ for smooth functions | **PASSED** |
| **Test 8** | CSV Signal Upload | Monotonic timestamps validated, trapezoidal quadrature | **PASSED** |
| **API** | Flask Endpoints | 11/11 REST API endpoints returning valid JSON payloads | **PASSED** |

---

## 9. Viva Voce & Academic Defense Q&A

**Q1: Why do we have both Sine and Cosine series for a function on $[0, L]$?**  
*Answer:* A function on $[0, L]$ is not periodic. To expand it into a Fourier series, we can extend it periodically over $[-L, L]$ in two natural ways: as an odd function $g(-t) = -g(t)$ (yielding the Half-Range Sine Series) or as an even function $g(-t) = g(t)$ (yielding the Half-Range Cosine Series). Both series represent the same function $f(x)$ inside $[0, L]$, but differ outside this interval.

**Q2: What is the Gibbs phenomenon and why doesn't increasing $N$ remove the overshoot?**  
*Answer:* The Gibbs phenomenon occurs because the trigonometric basis functions $\{\sin(nx), \cos(nx)\}$ are smooth (infinitely differentiable), while the target function has a jump discontinuity. Fourier series converge pointwise, not uniformly, near a jump. As $N \to \infty$, the overshoot width narrows to zero, but the peak amplitude remains at approximately $8.95\%$ of the jump height.

**Q3: Which expansion has lower error for a function where $f(a) \ne 0$ and $f(b) \ne 0$?**  
*Answer:* The Half-Range Cosine Series. The odd extension of the Sine series forces $S_N(a) = 0$ and $S_N(b) = 0$, creating artificial boundary jump discontinuities that introduce boundary Gibbs oscillations and slow convergence ($O(1/n)$). The even extension mirrors the boundary values smoothly, yielding continuous boundaries and faster $O(1/n^2)$ convergence.
