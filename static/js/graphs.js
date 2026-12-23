/**
 * FourierLab Visualization Engine (Plotly.js)
 * Clean mathematical styling with responsive design, gridlines, legends, and interactive hover.
 */

const GraphEngine = {
  // Common Plotly Layout Theme
  baseLayout: {
    font: { family: 'Inter, sans-serif', size: 12, color: '#334155' },
    paper_bgcolor: '#ffffff',
    plot_bgcolor: '#ffffff',
    hovermode: 'x unified',
    margin: { l: 55, r: 25, t: 35, b: 45 },
    xaxis: {
      gridcolor: '#f1f5f9',
      zerolinecolor: '#cbd5e1',
      zerolinewidth: 1.5,
      showgrid: true,
      linecolor: '#e2e8f0'
    },
    yaxis: {
      gridcolor: '#f1f5f9',
      zerolinecolor: '#cbd5e1',
      zerolinewidth: 1.5,
      showgrid: true,
      linecolor: '#e2e8f0'
    },
    legend: {
      orientation: 'h',
      yanchor: 'bottom',
      y: 1.02,
      xanchor: 'right',
      x: 1,
      bgcolor: 'rgba(255,255,255,0.85)'
    }
  },

  // Common Plotly Config
  defaultConfig: {
    responsive: true,
    displaylogo: false,
    modeBarButtonsToRemove: ['lasso2d', 'select2d'],
    toImageButtonOptions: {
      format: 'png',
      filename: 'fourierlab_plot',
      height: 600,
      width: 1000,
      scale: 2
    }
  },

  /**
   * Plot original function f(x)
   */
  plotFunction: function(elementId, x, y, title = 'Original Function f(x)') {
    const trace = {
      x: x,
      y: y,
      type: 'scatter',
      mode: 'lines',
      name: 'f(x)',
      line: { color: '#0284c7', width: 2.5 }
    };

    const layout = {
      ...this.baseLayout,
      title: { text: title, font: { size: 14, color: '#0f172a' } },
      xaxis: { ...this.baseLayout.xaxis, title: 'x' },
      yaxis: { ...this.baseLayout.yaxis, title: 'f(x)' }
    };

    Plotly.newPlot(elementId, [trace], layout, this.defaultConfig);
  },

  /**
   * Plot Fourier Approximation against Original Function
   */
  plotApproximation: function(elementId, x, yOrig, yApprox, seriesType = 'sine', numTerms = 10) {
    const isSine = seriesType.toLowerCase() === 'sine';
    const approxName = isSine ? `Sine S_{${numTerms}}(x)` : `Cosine C_{${numTerms}}(x)`;
    const approxColor = isSine ? '#2563eb' : '#059669';

    const traces = [
      {
        x: x,
        y: yOrig,
        type: 'scatter',
        mode: 'lines',
        name: 'Original f(x)',
        line: { color: '#94a3b8', width: 2, dash: 'dash' }
      },
      {
        x: x,
        y: yApprox,
        type: 'scatter',
        mode: 'lines',
        name: approxName,
        line: { color: approxColor, width: 2.5 }
      }
    ];

    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'x' },
      yaxis: { ...this.baseLayout.yaxis, title: 'Amplitude' }
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  },

  /**
   * Plot Both Sine & Cosine Approximations together with Original
   */
  plotBothSeries: function(elementId, x, yOrig, ySine, yCosine, numTerms = 10) {
    const traces = [
      {
        x: x,
        y: yOrig,
        type: 'scatter',
        mode: 'lines',
        name: 'Original f(x)',
        line: { color: '#64748b', width: 2.5 }
      },
      {
        x: x,
        y: ySine,
        type: 'scatter',
        mode: 'lines',
        name: `Sine Series (N=${numTerms})`,
        line: { color: '#2563eb', width: 2.2 }
      },
      {
        x: x,
        y: yCosine,
        type: 'scatter',
        mode: 'lines',
        name: `Cosine Series (N=${numTerms})`,
        line: { color: '#059669', width: 2.2 }
      }
    ];

    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'x' },
      yaxis: { ...this.baseLayout.yaxis, title: 'f(x) & Approximations' }
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  },

  /**
   * Plot Odd & Even Periodic Extensions
   */
  plotExtension: function(elementId, data, extensionType = 'both') {
    const traces = [];
    const tExt = data.t_extended;

    // 1. Target Extension Curve
    if (extensionType === 'odd' || extensionType === 'both') {
      traces.push({
        x: tExt,
        y: data.y_odd_extended,
        type: 'scatter',
        mode: 'lines',
        name: 'Odd Extension (T=2L)',
        line: { color: '#2563eb', width: 2 }
      });
      traces.push({
        x: tExt,
        y: data.y_sine_recon,
        type: 'scatter',
        mode: 'lines',
        name: 'Sine Series S_N(t)',
        line: { color: '#38bdf8', width: 1.8, dash: 'dot' }
      });
    }

    if (extensionType === 'even' || extensionType === 'both') {
      traces.push({
        x: tExt,
        y: data.y_even_extended,
        type: 'scatter',
        mode: 'lines',
        name: 'Even Extension (T=2L)',
        line: { color: '#059669', width: 2 }
      });
      traces.push({
        x: tExt,
        y: data.y_cosine_recon,
        type: 'scatter',
        mode: 'lines',
        name: 'Cosine Series C_N(t)',
        line: { color: '#34d399', width: 1.8, dash: 'dot' }
      });
    }

    // 2. Base Original Interval Highlight [0, L]
    const baseL = data.L;
    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'Shifted Time Coordinate t' },
      yaxis: { ...this.baseLayout.yaxis, title: 'Extended Function g(t)' },
      shapes: [
        {
          type: 'rect',
          xref: 'x',
          yref: 'paper',
          x0: 0,
          x1: baseL,
          y0: 0,
          y1: 1,
          fillcolor: 'rgba(37, 99, 235, 0.08)',
          line: { width: 1, color: '#3b82f6', dash: 'dash' }
        }
      ],
      annotations: [
        {
          x: baseL / 2,
          y: 0.95,
          xref: 'x',
          yref: 'paper',
          text: `Original Domain [0, L=${baseL.toFixed(2)}]`,
          showarrow: false,
          font: { size: 11, color: '#1e40af', weight: 'bold' }
        }
      ]
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  },

  /**
   * Plot Gibbs Phenomenon Overshoot with Highlight Box
   */
  plotGibbs: function(elementId, x, yOrig, yApprox, numTerms = 10) {
    const traces = [
      {
        x: x,
        y: yOrig,
        type: 'scatter',
        mode: 'lines',
        name: 'Discontinuous Wave',
        line: { color: '#0f172a', width: 2 }
      },
      {
        x: x,
        y: yApprox,
        type: 'scatter',
        mode: 'lines',
        name: `Fourier Series (N=${numTerms})`,
        line: { color: '#2563eb', width: 2.2 }
      }
    ];

    // Identify overshoot peak
    let maxVal = -Infinity;
    let maxIdx = 0;
    for (let i = 0; i < yApprox.length; i++) {
      if (yApprox[i] > maxVal) {
        maxVal = yApprox[i];
        maxIdx = i;
      }
    }
    const peakX = x[maxIdx];

    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'x' },
      yaxis: { ...this.baseLayout.yaxis, title: 'Amplitude' },
      annotations: [
        {
          x: peakX,
          y: maxVal,
          xref: 'x',
          yref: 'y',
          text: `Gibbs Peak: ${maxVal.toFixed(3)} (+8.95% overshoot)`,
          showarrow: true,
          arrowhead: 2,
          arrowcolor: '#e11d48',
          arrowsize: 1.2,
          font: { color: '#e11d48', size: 12, weight: 'bold' },
          bgcolor: '#ffe4e6',
          bordercolor: '#f43f5e',
          borderwidth: 1
        }
      ]
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  },

  /**
   * Plot Pointwise Error Curves |f(x) - Approx(x)|
   */
  plotPointwiseErrors: function(elementId, x, sineErr, cosErr) {
    const traces = [
      {
        x: x,
        y: sineErr,
        type: 'scatter',
        mode: 'lines',
        name: 'Sine Error |f(x) - S_N(x)|',
        line: { color: '#2563eb', width: 2 }
      },
      {
        x: x,
        y: cosErr,
        type: 'scatter',
        mode: 'lines',
        name: 'Cosine Error |f(x) - C_N(x)|',
        line: { color: '#059669', width: 2 }
      }
    ];

    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'x' },
      yaxis: { ...this.baseLayout.yaxis, title: 'Absolute Error |e(x)|' }
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  },

  /**
   * Plot Convergence Progression Curve (Error vs Number of Terms N)
   */
  plotConvergence: function(elementId, terms, sineRmse, cosRmse) {
    const traces = [
      {
        x: terms,
        y: sineRmse,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Sine RMSE vs N',
        line: { color: '#2563eb', width: 2 },
        marker: { size: 6 }
      },
      {
        x: terms,
        y: cosRmse,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Cosine RMSE vs N',
        line: { color: '#059669', width: 2 },
        marker: { size: 6 }
      }
    ];

    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'Number of Fourier Terms (N)' },
      yaxis: { ...this.baseLayout.yaxis, title: 'Root Mean Square Error (RMSE)' }
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  },

  /**
   * Plot Real-World Sampled Signal & Numerical Fourier Reconstruction
   */
  plotSignalExperiment: function(elementId, tOrig, yOrig, tFine, yRecon, seriesLabel = 'Reconstructed Fourier') {
    const traces = [
      {
        x: tOrig,
        y: yOrig,
        type: 'scatter',
        mode: 'markers',
        name: 'Sampled Points',
        marker: { color: '#e11d48', size: 6, symbol: 'circle' }
      },
      {
        x: tFine,
        y: yRecon,
        type: 'scatter',
        mode: 'lines',
        name: seriesLabel,
        line: { color: '#2563eb', width: 2.2 }
      }
    ];

    const layout = {
      ...this.baseLayout,
      xaxis: { ...this.baseLayout.xaxis, title: 'Time (s)' },
      yaxis: { ...this.baseLayout.yaxis, title: 'Amplitude' }
    };

    Plotly.newPlot(elementId, traces, layout, this.defaultConfig);
  }
};
