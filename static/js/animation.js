/**
 * FourierLab Harmonic Reconstruction Animation Controller
 * Shows how individual harmonics dynamically accumulate to form the target function.
 */

const AnimationEngine = {
  data: null,
  currentStep: 0,
  isPlaying: false,
  timerId: null,
  speedMs: 400, // default normal speed

  /**
   * Load animation data from API and initialize plot
   */
  loadData: async function(expr, a, b, seriesType = 'sine', numTerms = 15) {
    this.pause();
    this.currentStep = 0;

    const payload = {
      expression: expr,
      a: a,
      b: b,
      type: seriesType,
      num_terms: numTerms
    };

    try {
      const response = await fetch('/api/harmonics', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const res = await response.json();
      if (!res.success) {
        alert("Animation Error: " + res.error);
        return;
      }
      this.data = res;
      this.renderCurrentStep();
      this.updateUIStatus();
    } catch (err) {
      console.error("Failed to load animation harmonics:", err);
    }
  },

  /**
   * Render the current harmonic step
   */
  renderCurrentStep: function() {
    if (!this.data || !this.data.steps || this.data.steps.length === 0) return;

    const step = this.data.steps[this.currentStep];
    const x = this.data.x;
    const yOrig = this.data.y_original;
    const yHarm = step.harmonic_y;
    const yCum = step.cumulative_y;

    const traces = [
      {
        x: x,
        y: yOrig,
        type: 'scatter',
        mode: 'lines',
        name: 'Target f(x)',
        line: { color: '#94a3b8', width: 2, dash: 'dash' }
      },
      {
        x: x,
        y: yHarm,
        type: 'scatter',
        mode: 'lines',
        name: `Current: ${step.name}`,
        line: { color: '#0284c7', width: 1.8 }
      },
      {
        x: x,
        y: yCum,
        type: 'scatter',
        mode: 'lines',
        name: `Cumulative Reconstructed Sum`,
        line: { color: '#2563eb', width: 2.8 }
      }
    ];

    const layout = {
      ...GraphEngine.baseLayout,
      title: {
        text: `Reconstructing: ${this.data.expression} (Harmonic ${this.currentStep + 1} of ${this.data.steps.length})`,
        font: { size: 13, color: '#0f172a' }
      },
      xaxis: { ...GraphEngine.baseLayout.xaxis, title: 'x' },
      yaxis: { ...GraphEngine.baseLayout.yaxis, title: 'Amplitude' }
    };

    Plotly.react('anim-graph-container', traces, layout, GraphEngine.defaultConfig);
    this.updateUIStatus();
  },

  /**
   * Update step indicator and coeff details on UI
   */
  updateUIStatus: function() {
    if (!this.data) return;
    const step = this.data.steps[this.currentStep];
    const stepLabel = document.getElementById('anim-current-term-label');
    const coeffLabel = document.getElementById('anim-current-coeff-label');
    const progressBar = document.getElementById('anim-progress-bar');

    if (stepLabel) {
      stepLabel.innerText = `Step ${this.currentStep + 1} / ${this.data.steps.length}: ${step.name}`;
    }
    if (coeffLabel) {
      coeffLabel.innerHTML = `Coefficient: <b>${step.coeff_name} = ${step.coeff_val}</b>`;
    }
    if (progressBar) {
      const pct = ((this.currentStep + 1) / this.data.steps.length) * 100;
      progressBar.style.width = `${pct}%`;
    }
  },

  play: function() {
    if (this.isPlaying || !this.data) return;
    this.isPlaying = true;
    const playBtn = document.getElementById('btn-anim-play');
    if (playBtn) playBtn.innerHTML = `<i data-lucide="pause"></i> Pause`;
    lucide.createIcons();

    this.timerId = setInterval(() => {
      if (this.currentStep < this.data.steps.length - 1) {
        this.currentStep++;
        this.renderCurrentStep();
      } else {
        this.pause(); // Reached end
      }
    }, this.speedMs);
  },

  pause: function() {
    this.isPlaying = false;
    if (this.timerId) {
      clearInterval(this.timerId);
      this.timerId = null;
    }
    const playBtn = document.getElementById('btn-anim-play');
    if (playBtn) playBtn.innerHTML = `<i data-lucide="play"></i> Play`;
    if (window.lucide) lucide.createIcons();
  },

  restart: function() {
    this.pause();
    this.currentStep = 0;
    this.renderCurrentStep();
  },

  stepForward: function() {
    this.pause();
    if (this.data && this.currentStep < this.data.steps.length - 1) {
      this.currentStep++;
      this.renderCurrentStep();
    }
  },

  stepBackward: function() {
    this.pause();
    if (this.data && this.currentStep > 0) {
      this.currentStep--;
      this.renderCurrentStep();
    }
  },

  setSpeed: function(speedOption) {
    if (speedOption === 'slow') this.speedMs = 800;
    else if (speedOption === 'fast') this.speedMs = 150;
    else this.speedMs = 400; // normal

    if (this.isPlaying) {
      this.pause();
      this.play();
    }
  }
};
