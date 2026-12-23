/**
 * FourierLab Main Application Controller
 * Handles routing, API integration, KaTeX rendering, and UI interactions.
 */

// Global State
const AppState = {
  currentSection: 'dashboard',
  functionExpr: 'x',
  a: 0.0,
  b: 'pi',
  numTerms: 10,
  lastFourierData: null,
  lastErrorData: null,
  lastExtensionData: null
};

// Initialize Application on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
  initNavigation();
  initPresets();
  initFunctionAnalyzer();
  initFourierCalculator();
  initHarmonicsSection();
  initExtensionSection();
  initGibbsSection();
  initErrorAnalysis();
  initSignalSection();
  initKaTeX();
  if (window.lucide) lucide.createIcons();

  // Load initial function analysis
  analyzeCurrentFunction();
});

/**
 * Configure KaTeX Auto-rendering
 */
function initKaTeX() {
  if (typeof renderMathInElement === 'function') {
    renderMathInElement(document.body, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '$', right: '$', display: false },
        { left: '\\(', right: '\\)', display: false },
        { left: '\\[', right: '\\]', display: true }
      ],
      throwOnError: false
    });
  }
}

/**
 * Re-render math inside a specific element
 */
function renderMath(element) {
  if (element && typeof renderMathInElement === 'function') {
    renderMathInElement(element, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '$', right: '$', display: false },
        { left: '\\(', right: '\\)', display: false },
        { left: '\\[', right: '\\]', display: true }
      ],
      throwOnError: false
    });
  }
}

/**
 * Sidebar Navigation Router
 */
function initNavigation() {
  const navItems = document.querySelectorAll('.sidebar-nav .nav-item');
  navItems.forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();
      const targetSection = item.getAttribute('data-section');
      switchSection(targetSection);

      // On mobile, close sidebar after clicking
      const sidebar = document.getElementById('sidebar');
      if (sidebar && sidebar.classList.contains('mobile-open')) {
        sidebar.classList.remove('mobile-open');
      }
    });
  });

  // Mobile menu toggle
  const mobileToggle = document.getElementById('mobile-toggle');
  const sidebar = document.getElementById('sidebar');
  if (mobileToggle && sidebar) {
    mobileToggle.addEventListener('click', () => {
      sidebar.classList.toggle('mobile-open');
    });
  }

  // Dashboard quick start buttons
  document.querySelectorAll('.btn-jump-section').forEach(btn => {
    btn.addEventListener('click', (e) => {
      const section = btn.getAttribute('data-target');
      switchSection(section);
    });
  });
}

function switchSection(sectionId) {
  AppState.currentSection = sectionId;

  // Update Nav links
  document.querySelectorAll('.sidebar-nav .nav-item').forEach(item => {
    if (item.getAttribute('data-section') === sectionId) {
      item.classList.add('active');
    } else {
      item.classList.remove('active');
    }
  });

  // Update Views
  document.querySelectorAll('.view-section').forEach(sec => {
    if (sec.id === `view-${sectionId}`) {
      sec.classList.add('active-view');
    } else {
      sec.classList.remove('active-view');
    }
  });

  // Update Breadcrumb
  const breadcrumbEl = document.getElementById('topbar-breadcrumb-section');
  if (breadcrumbEl) {
    const formatted = sectionId.charAt(0).toUpperCase() + sectionId.slice(1);
    breadcrumbEl.innerText = formatted;
  }

  // Window resize trigger for Plotly graphs in newly visible container
  window.dispatchEvent(new Event('resize'));

  // Section specific on-mount hooks
  if (sectionId === 'harmonics') {
    AnimationEngine.loadData(AppState.functionExpr, AppState.a, AppState.b, 'sine', AppState.numTerms);
  } else if (sectionId === 'extension') {
    loadExtensions();
  } else if (sectionId === 'gibbs') {
    loadGibbs(10);
  } else if (sectionId === 'errors') {
    loadErrorAnalysis();
  }
}

/**
 * Load Preset functions from Backend
 */
async function initPresets() {
  const select = document.getElementById('preset-function-select');
  if (!select) return;

  try {
    const resp = await fetch('/api/presets');
    const data = await resp.json();
    if (data.success) {
      select.innerHTML = '<option value="">-- Choose a Preset or Enter Custom --</option>';
      data.presets.forEach(p => {
        const opt = document.createElement('option');
        opt.value = p.key;
        opt.innerText = p.name;
        opt.setAttribute('data-expr', p.expr);
        opt.setAttribute('data-a', p.default_a);
        opt.setAttribute('data-b', p.default_b);
        select.appendChild(opt);
      });
    }
  } catch (err) {
    console.error("Failed to load presets:", err);
  }

  select.addEventListener('change', () => {
    const selected = select.selectedOptions[0];
    if (selected && selected.value) {
      const expr = selected.getAttribute('data-expr');
      const a = selected.getAttribute('data-a');
      const b = selected.getAttribute('data-b');

      document.getElementById('input-expr').value = selected.value.includes('wave') ? selected.value : expr;
      document.getElementById('input-limit-a').value = a;
      document.getElementById('input-limit-b').value = b;

      analyzeCurrentFunction();
    }
  });
}

/**
 * Module 1: Function Analyzer
 */
function initFunctionAnalyzer() {
  const btnAnalyze = document.getElementById('btn-analyze-func');
  if (btnAnalyze) {
    btnAnalyze.addEventListener('click', () => {
      analyzeCurrentFunction();
    });
  }
}

async function analyzeCurrentFunction() {
  const exprInput = document.getElementById('input-expr');
  const aInput = document.getElementById('input-limit-a');
  const bInput = document.getElementById('input-limit-b');
  const termsInput = document.getElementById('input-terms');

  const expr = exprInput ? exprInput.value.trim() : AppState.functionExpr;
  const a = aInput ? aInput.value.trim() : AppState.a;
  const b = bInput ? bInput.value.trim() : AppState.b;
  const numTerms = termsInput ? parseInt(termsInput.value) || 10 : 10;

  AppState.functionExpr = expr;
  AppState.a = a;
  AppState.b = b;
  AppState.numTerms = numTerms;

  const statusBadge = document.getElementById('func-validation-badge');
  if (statusBadge) {
    statusBadge.innerHTML = `<span class="badge badge-blue"><span class="spinner"></span> Validating function...</span>`;
  }

  try {
    const resp = await fetch('/api/function/validate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expression: expr, a: a, b: b })
    });
    const res = await resp.json();

    if (!res.success) {
      if (statusBadge) statusBadge.innerHTML = `<span class="badge badge-rose">Error: ${res.error}</span>`;
      return;
    }

    if (statusBadge) {
      statusBadge.innerHTML = `<span class="badge badge-emerald">Valid Expression</span>`;
    }

    // Update info cards
    const mathDisplay = document.getElementById('func-math-display');
    const domainDisplay = document.getElementById('func-domain-display');
    const periodDisplay = document.getElementById('func-period-display');

    if (mathDisplay) {
      mathDisplay.innerHTML = `$$f(x) = ${res.latex}$$`;
      renderMath(mathDisplay);
    }
    if (domainDisplay) {
      domainDisplay.innerText = `[${res.a}, ${res.b}] (Length L = ${res.L.toFixed(3)})`;
    }
    if (periodDisplay) {
      periodDisplay.innerText = `Period T = 2L = ${res.period_2L.toFixed(3)}`;
    }

    // Plot original function
    GraphEngine.plotFunction('func-graph-container', res.x, res.y, `Function f(x) on [${res.a}, ${res.b}]`);

  } catch (err) {
    if (statusBadge) statusBadge.innerHTML = `<span class="badge badge-rose">Validation failed</span>`;
  }
}

/**
 * Module 2: Fourier Series Calculator
 */
function initFourierCalculator() {
  document.getElementById('btn-calc-sine')?.addEventListener('click', () => runFourierCalculation('sine'));
  document.getElementById('btn-calc-cosine')?.addEventListener('click', () => runFourierCalculation('cosine'));
  document.getElementById('btn-calc-both')?.addEventListener('click', () => runFourierCalculation('both'));
}

async function runFourierCalculation(type) {
  const expr = AppState.functionExpr;
  const a = AppState.a;
  const b = AppState.b;
  const numTerms = AppState.numTerms;

  const endpoint = type === 'sine' ? '/api/fourier/sine' : (type === 'cosine' ? '/api/fourier/cosine' : '/api/fourier/both');

  try {
    const resp = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ expression: expr, a: a, b: b, num_terms: numTerms })
    });
    const data = await resp.json();
    if (!data.success) {
      alert("Fourier Calculation Failed: " + data.error);
      return;
    }

    AppState.lastFourierData = data;
    renderFourierResults(type, data);

  } catch (err) {
    console.error("Calculation request failed:", err);
  }
}

function renderFourierResults(type, data) {
  const mathCard = document.getElementById('calc-series-math-card');
  const tutorContainer = document.getElementById('calc-tutor-container');
  const tableBody = document.getElementById('calc-coeffs-table-body');

  // Math expansion KaTeX display
  if (mathCard) {
    if (type === 'sine') {
      mathCard.innerHTML = `<div class="math-banner"><b>Half-Range Sine Expansion:</b><br>$$${data.series_latex}$$</div>`;
    } else if (type === 'cosine') {
      mathCard.innerHTML = `<div class="math-banner"><b>Half-Range Cosine Expansion:</b><br>$$${data.series_latex}$$</div>`;
    } else {
      mathCard.innerHTML = `
        <div class="math-banner"><b>Sine Expansion:</b><br>$$${data.sine.series_latex}$$</div>
        <div class="math-banner"><b>Cosine Expansion:</b><br>$$${data.cosine.series_latex}$$</div>
      `;
    }
    renderMath(mathCard);
  }

  // Coefficients Table
  if (tableBody) {
    tableBody.innerHTML = '';
    const coeffs = type === 'sine' ? data.coefficients : (type === 'cosine' ? data.coefficients : data.sine.coefficients.concat(data.cosine.coefficients));
    coeffs.forEach(c => {
      const row = document.createElement('tr');
      const isZero = Math.abs(c.value) < 1e-10;
      row.innerHTML = `
        <td><b>$${c.name}$</b></td>
        <td><b>${c.value.toFixed(6)}</b></td>
        <td>$${c.latex}$</td>
        <td>${isZero ? '<span class="badge badge-amber">Zero Harmonic</span>' : (c.is_symbolic ? '<span class="badge badge-emerald">Exact Symbolic</span>' : '<span class="badge badge-blue">Numerical Quad</span>')}</td>
      `;
      tableBody.appendChild(row);
    });
    renderMath(tableBody);
  }

  // Step-by-Step Mathematical Tutor
  if (tutorContainer) {
    tutorContainer.innerHTML = '';
    const tutorSteps = type === 'both' ? data.sine.tutor_steps : data.tutor_steps;
    tutorSteps.forEach(s => {
      const stepEl = document.createElement('div');
      stepEl.className = 'tutor-step-card';
      stepEl.innerHTML = `
        <div class="tutor-step-header">
          <span class="step-num-pill">${s.step}</span>
          <span>Step ${s.step}: ${s.title}</span>
        </div>
        <div class="tutor-step-body">
          <p>${s.content}</p>
          <div class="tutor-formula-box">$$${s.formula}$$</div>
        </div>
      `;
      tutorContainer.appendChild(stepEl);
    });
    renderMath(tutorContainer);
  }

  // Graph Visualization
  if (type === 'sine') {
    GraphEngine.plotApproximation('calc-graph-container', data.x, data.y_original, data.y_approx, 'sine', data.num_terms);
  } else if (type === 'cosine') {
    GraphEngine.plotApproximation('calc-graph-container', data.x, data.y_original, data.y_approx, 'cosine', data.num_terms);
  } else {
    GraphEngine.plotBothSeries('calc-graph-container', data.x, data.y_original, data.sine.y_approx, data.cosine.y_approx, data.num_terms);
  }
}

/**
 * Feature 1: Harmonic Animation Setup
 */
function initHarmonicsSection() {
  document.getElementById('btn-anim-play')?.addEventListener('click', () => {
    if (AnimationEngine.isPlaying) AnimationEngine.pause();
    else AnimationEngine.play();
  });
  document.getElementById('btn-anim-restart')?.addEventListener('click', () => AnimationEngine.restart());
  document.getElementById('btn-anim-prev')?.addEventListener('click', () => AnimationEngine.stepBackward());
  document.getElementById('btn-anim-next')?.addEventListener('click', () => AnimationEngine.stepForward());

  document.getElementById('anim-series-select')?.addEventListener('change', (e) => {
    AnimationEngine.loadData(AppState.functionExpr, AppState.a, AppState.b, e.target.value, AppState.numTerms);
  });

  document.getElementById('anim-speed-select')?.addEventListener('change', (e) => {
    AnimationEngine.setSpeed(e.target.value);
  });
}

/**
 * Feature 2: Odd & Even Extensions
 */
function initExtensionSection() {
  document.getElementById('btn-ext-odd')?.addEventListener('click', () => {
    if (AppState.lastExtensionData) GraphEngine.plotExtension('extension-graph-container', AppState.lastExtensionData, 'odd');
  });
  document.getElementById('btn-ext-even')?.addEventListener('click', () => {
    if (AppState.lastExtensionData) GraphEngine.plotExtension('extension-graph-container', AppState.lastExtensionData, 'even');
  });
  document.getElementById('btn-ext-both')?.addEventListener('click', () => {
    if (AppState.lastExtensionData) GraphEngine.plotExtension('extension-graph-container', AppState.lastExtensionData, 'both');
  });
}

async function loadExtensions() {
  try {
    const resp = await fetch('/api/extension', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        expression: AppState.functionExpr,
        a: AppState.a,
        b: AppState.b,
        num_periods: 2,
        num_terms: AppState.numTerms
      })
    });
    const data = await resp.json();
    if (!data.success) return;

    AppState.lastExtensionData = data;
    GraphEngine.plotExtension('extension-graph-container', data, 'both');

    // Update Pedagogical Insights
    const oddInfo = document.getElementById('ext-odd-info');
    const evenInfo = document.getElementById('ext-even-info');
    const periodInfo = document.getElementById('ext-period-info');

    if (oddInfo) oddInfo.innerText = data.pedagogical_insights.odd_extension;
    if (evenInfo) evenInfo.innerText = data.pedagogical_insights.even_extension;
    if (periodInfo) periodInfo.innerText = data.pedagogical_insights.periodicity;

  } catch (err) {
    console.error("Error loading extensions:", err);
  }
}

/**
 * Feature 3: Gibbs Phenomenon
 */
function initGibbsSection() {
  document.querySelectorAll('.btn-gibbs-term').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.btn-gibbs-term').forEach(b => b.classList.remove('btn-primary'));
      document.querySelectorAll('.btn-gibbs-term').forEach(b => b.classList.add('btn-secondary'));
      btn.classList.remove('btn-secondary');
      btn.classList.add('btn-primary');
      const terms = parseInt(btn.getAttribute('data-terms'));
      loadGibbs(terms);
    });
  });
}

async function loadGibbs(numTerms) {
  try {
    const resp = await fetch('/api/fourier/sine', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        expression: 'Square wave',
        a: 0.0,
        b: 2.0,
        num_terms: numTerms
      })
    });
    const data = await resp.json();
    if (!data.success) return;

    GraphEngine.plotGibbs('gibbs-graph-container', data.x, data.y_original, data.y_approx, numTerms);
  } catch (err) {
    console.error("Failed to load Gibbs data:", err);
  }
}

/**
 * Feature 4: Error Analysis Engine
 */
function initErrorAnalysis() {
  document.getElementById('btn-run-error-analysis')?.addEventListener('click', loadErrorAnalysis);
}

async function loadErrorAnalysis() {
  try {
    const resp = await fetch('/api/error-analysis', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        expression: AppState.functionExpr,
        a: AppState.a,
        b: AppState.b,
        num_terms: AppState.numTerms,
        include_progression: true
      })
    });
    const data = await resp.json();
    if (!data.success) return;

    AppState.lastErrorData = data;

    // Update Metric Cards
    document.getElementById('err-sine-mae').innerText = data.sine.mae.toFixed(6);
    document.getElementById('err-sine-rmse').innerText = data.sine.rmse.toFixed(6);
    document.getElementById('err-cos-mae').innerText = data.cosine.mae.toFixed(6);
    document.getElementById('err-cos-rmse').innerText = data.cosine.rmse.toFixed(6);

    // Update Verdict
    const verdictEl = document.getElementById('err-verdict-banner');
    if (verdictEl) {
      verdictEl.innerHTML = `
        <div class="card-title"><i data-lucide="award"></i> Analytical Accuracy Verdict: <b>${data.winner}</b></div>
        <p style="margin-top: 6px; font-size: 14px; color: var(--slate-700);">${data.verdict}</p>
      `;
      if (window.lucide) lucide.createIcons();
    }

    // Plot Pointwise Error
    GraphEngine.plotPointwiseErrors('err-pointwise-graph-container', data.x, data.sine.pointwise_error, data.cosine.pointwise_error);

    // Plot Convergence
    if (data.progression) {
      GraphEngine.plotConvergence('err-progression-graph-container', data.progression.terms, data.progression.sine_rmse, data.progression.cosine_rmse);
    }

  } catch (err) {
    console.error("Error analysis failed:", err);
  }
}

/**
 * Feature 5: Real-World Signal Experiments
 */
function initSignalSection() {
  document.getElementById('btn-gen-signal')?.addEventListener('click', () => SignalEngine.generateSignal());
  document.getElementById('signal-recon-type')?.addEventListener('change', () => SignalEngine.renderResults());

  // CSV Drag and Drop
  const dropZone = document.getElementById('csv-drop-zone');
  const fileInput = document.getElementById('csv-file-input');

  if (dropZone && fileInput) {
    dropZone.addEventListener('click', () => fileInput.click());
    dropZone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropZone.style.borderColor = 'var(--blue-500)';
    });
    dropZone.addEventListener('dragleave', () => {
      dropZone.style.borderColor = 'var(--border-color)';
    });
    dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropZone.style.borderColor = 'var(--border-color)';
      if (e.dataTransfer.files.length > 0) {
        SignalEngine.uploadCSV(e.dataTransfer.files[0]);
      }
    });
    fileInput.addEventListener('change', (e) => {
      if (e.target.files.length > 0) {
        SignalEngine.uploadCSV(e.target.files[0]);
      }
    });
  }

  // Load initial synthetic waveform
  SignalEngine.generateSignal();
}
