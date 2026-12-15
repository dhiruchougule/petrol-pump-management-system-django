// Shared Chart.js defaults + helper to build a chart from a plain config object
(function () {
  if (!window.Chart) return;
  Chart.defaults.color = "#8d9cbc";
  Chart.defaults.font.family = '"Inter","Segoe UI",system-ui,sans-serif';
  Chart.defaults.borderColor = "rgba(141,156,188,.12)";
  Chart.defaults.plugins.legend.labels.usePointStyle = true;

  var PALETTE = ["#3b82f6", "#22bfd6", "#8b5cf6", "#f5a524", "#22c55e", "#f4525c", "#ec4899"];
  var inr = function (v) { return "₹" + Number(v).toLocaleString("en-IN", { maximumFractionDigits: 0 }); };

  window.PumpCharts = {
    palette: PALETTE, inr: inr,
    make: function (canvasId, type, labels, datasets, opts) {
      var el = document.getElementById(canvasId);
      if (!el) return null;
      opts = opts || {};
      var isRound = type === "doughnut" || type === "pie";
      datasets = datasets.map(function (d, i) {
        var c = PALETTE[i % PALETTE.length];
        if (isRound) return Object.assign({ backgroundColor: PALETTE, borderColor: "#111a2f", borderWidth: 3 }, d);
        if (type === "line") {
          var ctx = el.getContext("2d"), g = ctx.createLinearGradient(0, 0, 0, 280);
          g.addColorStop(0, "rgba(59,130,246,.35)"); g.addColorStop(1, "rgba(59,130,246,0)");
          return Object.assign({ borderColor: c, backgroundColor: g, fill: true, tension: .38, borderWidth: 2.5,
            pointRadius: 3, pointBackgroundColor: c, pointHoverRadius: 6 }, d);
        }
        return Object.assign({ backgroundColor: c, borderRadius: 7, maxBarThickness: 46 }, d);
      });
      return new Chart(el, {
        type: type, data: { labels: labels, datasets: datasets },
        options: Object.assign({
          responsive: true, maintainAspectRatio: false,
          interaction: { mode: "index", intersect: false },
          plugins: {
            legend: { display: datasets.length > 1 || isRound, position: isRound ? "bottom" : "top" },
            tooltip: { backgroundColor: "#0b1226", borderColor: "#2a4274", borderWidth: 1, padding: 10,
              callbacks: { label: function (c) { var v = c.parsed.y !== undefined ? c.parsed.y : c.parsed;
                return " " + c.dataset.label + ": " + (opts.plain ? Number(v).toLocaleString("en-IN") : inr(v)); } } }
          },
          scales: isRound ? {} : { x: { grid: { display: false } },
            y: { beginAtZero: true, ticks: { callback: function (v) { return opts.plain ? v : inr(v); } } } },
          cutout: isRound ? "66%" : undefined
        }, opts.chartOptions || {})
      });
    }
  };
})();
