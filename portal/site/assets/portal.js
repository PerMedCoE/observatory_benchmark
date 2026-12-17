/* Interactive plots of the CBM benchmark results portal.
   Data: window.PORTAL_SERIES[test] (series CSVs, as stored) and, for the convergence view,
   points copied from results_long.csv into the page. Nothing is computed from the data except
   drawing it; traces are added in the stored order (reference first, then tools alphabetically). */
(function () {
  "use strict";
  var LIGHT = { fg: "#1a1a1a", muted: "#565656", line: "#d4d4d4", ref: "#000000", bg: "#ffffff" };

  function themeColours() {
    var cs = getComputedStyle(document.documentElement);
    var g = function (n) { return cs.getPropertyValue(n).trim(); };
    return { fg: g("--fg"), muted: g("--muted"), line: g("--line"), ref: g("--ref"), bg: g("--bg") };
  }

  function baseTool(name) { return name.split(" (")[0]; }

  function seriesTraces(cfg, st, col) {
    var all = (window.PORTAL_SERIES || {})[cfg.test] || [];
    var traces = [], perTool = {};
    all.forEach(function (s) {
      if (!(cfg.x in s.cols) || !(cfg.y in s.cols)) return;
      if (cfg.variant_filter && s.variant !== cfg.variant_filter) return;
      if (s.kind === "reference" && cfg.tools_only) return;
      if (s.kind === "tool") { var b = baseTool(s.tool); (perTool[b] = perTool[b] || []).push(s); }
    });
    all.forEach(function (s) {
      if (!(cfg.x in s.cols) || !(cfg.y in s.cols)) return;
      if (cfg.variant_filter && s.variant !== cfg.variant_filter) return;
      var n = s.cols[cfg.x].length;
      if (s.kind === "reference") {
        if (cfg.tools_only) return;
        var exp = s.variant === "experimental";
        traces.push({
          type: "scatter", x: s.cols[cfg.x], y: s.cols[cfg.y], name: exp ? "Experimental" : (cfg.ref_label || "Reference"),
          mode: exp ? "markers" : "lines", legendgroup: "Reference",
          line: { color: col.ref, width: 1.6, dash: "dash" },
          marker: { color: col.ref, size: 8, symbol: "circle-open", line: { color: col.ref, width: 1.6 } },
          visible: st.hidden.Reference ? false : true, meta: { tool: "Reference" },
          hovertemplate: (exp ? "Experimental" : (cfg.ref_label || "Reference")) + "<br>%{x}<br>%{y}<extra></extra>"
        });
        return;
      }
      var b = baseTool(s.tool), t = cfg.tools[b] || { colour: "#777", marker: "circle", dash: "solid" };
      var group = perTool[b], k = group.indexOf(s), opacity = 1, dash = t.dash, width = 1.8;
      if (cfg.runs) {
        if (st.runs === "finest" && !s.finest) return;
        if (st.runs === "all") { opacity = 0.3 + 0.7 * (k + 1) / group.length; width = s.finest ? 2.2 : 1.4; }
      } else if (k > 0) { opacity = 0.6; dash = "dot"; }
      var label = s.tool + (s.variant ? ", " + s.variant : "");
      traces.push({
        type: "scatter", x: s.cols[cfg.x], y: s.cols[cfg.y], name: label, legendgroup: b,
        mode: n <= 150 ? "lines+markers" : "lines", opacity: opacity,
        line: { color: t.colour, width: width, dash: dash },
        marker: { color: t.colour, symbol: t.marker, size: 6 },
        visible: st.hidden[b] ? false : true, meta: { tool: b },
        hovertemplate: label.replace(/</g, "&lt;") + "<br>%{x}<br>%{y}<extra></extra>"
      });
    });
    return traces;
  }

  function convergenceTraces(cfg, st) {
    var traces = [];
    Object.keys(cfg.tools).forEach(function (tool) {
      var pts = cfg.points.filter(function (p) { return p.tool === tool && p.metric === st.metric; });
      if (!pts.length) return;
      var t = cfg.tools[tool];
      traces.push({
        type: "scatter", mode: "lines+markers", name: tool, legendgroup: tool,
        x: pts.map(function (p) { return p.dx; }), y: pts.map(function (p) { return p.value; }),
        text: pts.map(function (p) { return p.variant + "; time step " + p.time_step; }),
        line: { color: t.colour, width: 1.8, dash: t.dash }, marker: { color: t.colour, symbol: t.marker, size: 8 },
        visible: st.hidden[tool] ? false : true, meta: { tool: tool },
        hovertemplate: tool + "<br>%{text}<br>grid spacing %{x} um<br>%{y} %<extra></extra>"
      });
    });
    return traces;
  }

  function layout(cfg, st, col, forExport) {
    var conv = cfg.id === "convergence";
    var xl = conv ? "Grid spacing (um)" : cfg.x_label, yl = conv ? "Mean relative error (%)" : cfg.y_label;
    var ax = function (title, log) {
      return { title: { text: title }, type: log ? "log" : "linear", color: col.fg, gridcolor: col.line,
               linecolor: col.fg, zeroline: false, ticks: "outside", automargin: true };
    };
    return {
      xaxis: ax(xl, st.logx), yaxis: ax(yl, st.logy),
      paper_bgcolor: forExport ? "#ffffff" : "rgba(0,0,0,0)", plot_bgcolor: forExport ? "#ffffff" : "rgba(0,0,0,0)",
      font: { family: "system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif", size: 13, color: col.fg },
      margin: { l: 60, r: 16, t: forExport ? 40 : 10, b: 10 },
      title: forExport ? { text: conv ? cfg.names[st.metric] : cfg.title } : undefined,
      legend: { orientation: "h", x: 0, y: -0.2, yanchor: "top", itemclick: false, itemdoubleclick: false, traceorder: "normal" },
      hovermode: "closest", showlegend: true
    };
  }

  function setup(fig) {
    var cfg = JSON.parse(fig.querySelector("script.plotcfg").textContent);
    var area = fig.querySelector(".plotarea");
    var q = function (r) { return fig.querySelector('[data-role="' + r + '"]'); };
    var st = { hidden: {}, runs: "finest", logx: q("logx").checked, logy: q("logy").checked,
               metric: q("metric") ? q("metric").value : null };
    var traces = function (col) { return cfg.id === "convergence" ? convergenceTraces(cfg, st) : seriesTraces(cfg, st, col); };
    var draw = function () {
      var col = themeColours();
      var lay = layout(cfg, st, col, false);
      lay.width = area.clientWidth || undefined;
      lay.height = area.clientHeight || undefined;
      if (area.clientWidth && area.clientWidth < 600) { lay.legend.y = -0.42; lay.legend.font = { size: 11 }; }
      Plotly.react(area, traces(col), lay,
                   { responsive: false, displaylogo: false, modeBarButtonsToRemove: ["toImage", "sendDataToCloud", "lasso2d", "select2d"] });
    };
    fig.querySelectorAll('.chips input[type="checkbox"]').forEach(function (cb) {
      cb.addEventListener("change", function () { st.hidden[cb.dataset.tool] = !cb.checked; draw(); });
    });
    ["logx", "logy"].forEach(function (r) { q(r).addEventListener("change", function () { st[r] = q(r).checked; draw(); }); });
    if (q("runs")) q("runs").addEventListener("change", function () { st.runs = q("runs").value; draw(); });
    if (q("metric")) q("metric").addEventListener("change", function () { st.metric = q("metric").value; draw(); });
    ["svg", "png"].forEach(function (fmt) {
      q(fmt).addEventListener("click", function () {
        Plotly.downloadImage({ data: traces(LIGHT), layout: layout(cfg, st, LIGHT, true) },
          { format: fmt, filename: cfg.test + "_" + cfg.id, width: 1000, height: 620, scale: fmt === "png" ? 2 : 1 });
      });
    });
    document.addEventListener("cbm-theme", draw);
    var tmr = null;
    window.addEventListener("resize", function () { clearTimeout(tmr); tmr = setTimeout(draw, 150); });
    draw();
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (window.Plotly) document.querySelectorAll("figure.plot").forEach(setup);
    document.querySelectorAll('input[data-role="details"]').forEach(function (cb) {
      var sec = cb.closest("section");
      var f = function () { sec.classList.toggle("hide-details", !cb.checked); };
      cb.addEventListener("change", f); f();
    });
  });
})();
