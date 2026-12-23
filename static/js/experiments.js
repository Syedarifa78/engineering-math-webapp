/**
 * FourierLab Real-World Signal Experiment Engine
 * Handles synthetic periodic signals and CSV file upload analysis.
 */

const SignalEngine = {
  currentData: null,

  /**
   * Generate synthetic signal from UI controls
   */
  generateSignal: async function() {
    const waveform = document.getElementById('signal-wave-select').value;
    const frequency = parseFloat(document.getElementById('signal-freq-input').value) || 1.0;
    const amplitude = parseFloat(document.getElementById('signal-amp-input').value) || 1.0;
    const noise = parseFloat(document.getElementById('signal-noise-input').value) || 0.0;
    const numTerms = parseInt(document.getElementById('signal-terms-input').value) || 15;

    const payload = {
      waveform: waveform,
      frequency: frequency,
      amplitude: amplitude,
      noise: noise,
      num_terms: numTerms
    };

    try {
      const resp = await fetch('/api/signal/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await resp.json();
      if (!data.success) {
        alert("Signal Generation Failed: " + data.error);
        return;
      }
      this.currentData = data;
      this.renderResults();
    } catch (err) {
      console.error("Signal generation error:", err);
    }
  },

  /**
   * Upload and process CSV signal file
   */
  uploadCSV: async function(file) {
    if (!file) return;
    const numTerms = parseInt(document.getElementById('signal-terms-input').value) || 15;
    const formData = new FormData();
    formData.append('signal_file', file);
    formData.append('num_terms', numTerms);

    const statusEl = document.getElementById('csv-upload-status');
    if (statusEl) statusEl.innerHTML = `<span class="badge badge-blue"><span class="spinner"></span> Processing CSV data...</span>`;

    try {
      const resp = await fetch('/api/signal/upload', {
        method: 'POST',
        body: formData
      });
      const data = await resp.json();
      if (!data.success) {
        if (statusEl) statusEl.innerHTML = `<span class="badge badge-rose">Error: ${data.error}</span>`;
        return;
      }
      if (statusEl) statusEl.innerHTML = `<span class="badge badge-emerald">Successfully processed ${data.num_samples} points!</span>`;
      this.currentData = data;
      this.renderResults();
    } catch (err) {
      if (statusEl) statusEl.innerHTML = `<span class="badge badge-rose">Upload failed: ${err.message}</span>`;
    }
  },

  /**
   * Render Graphs and Metrics on UI
   */
  renderResults: function() {
    if (!this.currentData) return;
    const data = this.currentData;

    // Render Reconstruction Graph (Sine vs Cosine)
    const seriesChoice = document.getElementById('signal-recon-type')?.value || 'both';
    
    if (seriesChoice === 'sine') {
      GraphEngine.plotSignalExperiment('signal-graph-container', data.t_orig, data.y_orig, data.t_fine, data.y_sine_recon, 'Sine Expansion');
    } else if (seriesChoice === 'cosine') {
      GraphEngine.plotSignalExperiment('signal-graph-container', data.t_orig, data.y_orig, data.t_fine, data.y_cos_recon, 'Cosine Expansion');
    } else {
      // Both
      const traces = [
        {
          x: data.t_orig,
          y: data.y_orig,
          type: 'scatter',
          mode: 'markers',
          name: 'Sampled Points',
          marker: { color: '#0f172a', size: 5 }
        },
        {
          x: data.t_fine,
          y: data.y_sine_recon,
          type: 'scatter',
          mode: 'lines',
          name: 'Sine Approx S_N(t)',
          line: { color: '#2563eb', width: 2 }
        },
        {
          x: data.t_fine,
          y: data.y_cos_recon,
          type: 'scatter',
          mode: 'lines',
          name: 'Cosine Approx C_N(t)',
          line: { color: '#059669', width: 2 }
        }
      ];
      Plotly.newPlot('signal-graph-container', traces, GraphEngine.baseLayout, GraphEngine.defaultConfig);
    }

    // Update Error Metrics
    const sineRmseEl = document.getElementById('signal-sine-rmse');
    const cosRmseEl = document.getElementById('signal-cos-rmse');
    const sineMaeEl = document.getElementById('signal-sine-mae');
    const cosMaeEl = document.getElementById('signal-cos-mae');

    if (sineRmseEl) sineRmseEl.innerText = data.sine_error.rmse.toFixed(5);
    if (cosRmseEl) cosRmseEl.innerText = data.cos_error.rmse.toFixed(5);
    if (sineMaeEl) sineMaeEl.innerText = data.sine_error.mae.toFixed(5);
    if (cosMaeEl) cosMaeEl.innerText = data.cos_error.mae.toFixed(5);
  }
};
