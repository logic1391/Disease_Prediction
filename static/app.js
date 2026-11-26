/* Progressive enhancement for Disease Prediction.
 * Without this file every screen, sample link and form still works through
 * plain links and form POSTs; with it, screens switch without a reload and
 * predictions come back from /api/predict/<disease> as JSON. */
(function () {
  "use strict";

  var DISEASES = window.DISEASES || {};
  var root = document.documentElement;

  /* ---------------- theme ---------------- */

  var toggle = document.querySelector(".theme-toggle");
  function currentTheme() {
    if (root.dataset.theme) return root.dataset.theme;
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  function labelToggle() {
    var next = currentTheme() === "dark" ? "light" : "dark";
    toggle.setAttribute("aria-label", "Switch to " + next + " theme");
    toggle.title = "Switch to " + next + " theme";
  }
  if (toggle) {
    labelToggle();
    toggle.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) {}
      labelToggle();
    });
  }

  /* ---------------- screens ---------------- */

  var screens = Array.prototype.slice.call(document.querySelectorAll("[data-screen]"));
  var tabLinks = Array.prototype.slice.call(document.querySelectorAll(".tabs a[data-nav]"));

  function pathFor(name) { return name === "overview" ? "/" : "/" + name; }
  function titleFor(name) {
    var d = DISEASES[name];
    return (d ? d.title + " prediction · " : "") + "Disease Prediction";
  }

  function show(name, opts) {
    opts = opts || {};
    var found = false;
    screens.forEach(function (s) {
      var on = s.dataset.screen === name;
      s.hidden = !on;
      if (on) found = true;
    });
    if (!found) return false;
    tabLinks.forEach(function (a) {
      if (a.dataset.nav === name) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    });
    document.body.dataset.section = name;
    document.title = titleFor(name);
    if (opts.push) history.pushState({ screen: name }, "", pathFor(name));
    if (opts.focus) {
      window.scrollTo(0, 0);
      var h = document.querySelector('[data-screen="' + name + '"] h1');
      if (h) h.focus({ preventScroll: true });
    }
    return true;
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[data-nav]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    if (show(a.dataset.nav, { push: true, focus: true })) e.preventDefault();
  });

  window.addEventListener("popstate", function () {
    var name = location.pathname.replace(/^\//, "") || "overview";
    show(DISEASES[name] ? name : "overview", { focus: true });
  });

  // A no-JS form POST leaves the URL on /predict_<disease>; tidy it.
  if (/^\/predict_/.test(location.pathname)) {
    history.replaceState({ screen: document.body.dataset.section }, "", pathFor(document.body.dataset.section));
  }

  /* ---------------- help toggletips ---------------- */

  var helps = Array.prototype.slice.call(document.querySelectorAll("details.help"));
  function closeHelps(except) {
    helps.forEach(function (d) { if (d !== except) d.open = false; });
  }
  helps.forEach(function (d) {
    d.addEventListener("toggle", function () {
      if (!d.open) return;
      closeHelps(d);
      // Keep the bubble inside the viewport.
      var pop = d.querySelector(".help-pop");
      pop.style.left = ""; pop.style.right = "";
      var rect = pop.getBoundingClientRect();
      if (rect.right > window.innerWidth - 8) { pop.style.left = "auto"; pop.style.right = "0"; }
    });
  });
  document.addEventListener("click", function (e) {
    if (!e.target.closest("details.help")) closeHelps(null);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var open = helps.filter(function (d) { return d.open; })[0];
    if (open) { open.open = false; open.querySelector("summary").focus(); }
  });

  /* ---------------- forms ---------------- */

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function icon(name) {
    return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><use href="#i-' + name + '"/></svg>';
  }

  // Mirrors the result_body macro in templates/index.html.
  function resultHTML(d, r) {
    var html =
      '<div class="verdict ' + (r.positive ? "is-positive" : "is-negative") + '">' +
      icon(r.positive ? "alert" : "check") +
      "<span>" + (r.positive ? "Flagged by the model" : "Not flagged by the model") + "</span></div>" +
      '<h3 class="result-headline" tabindex="-1">' + esc(r.label) + "</h3>";

    if (r.probability !== null && r.probability !== undefined) {
      var pct = Math.round(r.probability * 100);
      html +=
        '<div class="readout"><span class="readout-value">' + (pct === 0 ? "&lt;1" : pct === 100 ? "&gt;99" : pct) + "<small>%</small></span>" +
        '<span class="readout-caption">estimated probability of heart disease</span></div>' +
        '<div class="scale scale--prob" style="--pos: 0%" data-pos="' + pct + '%">' +
        '<div class="scale-track"><div class="scale-fill"></div><div class="scale-mark" style="--at: 50%"></div></div>' +
        '<div class="scale-ticks"><span>0%</span><span>50% threshold</span><span>100%</span></div></div>' +
        '<p class="result-note">The model flags patients at 50% or above. This is the logistic regression model’s own probability estimate.</p>';
    } else {
      var s = r.decision_score;
      var clamped = Math.max(-3, Math.min(3, s));
      var pos = ((clamped + 3) / 6 * 100).toFixed(1) + "%";
      var sign = s >= 0 ? "+" : "−";
      html +=
        '<div class="readout"><span class="readout-value">' + sign + Math.abs(s).toFixed(2) + "</span>" +
        '<span class="readout-caption">decision score (not a probability)</span></div>' +
        '<div class="scale scale--score" style="--pos: 50%" data-pos="' + pos + '">' +
        '<div class="scale-track"><div class="scale-band"></div><div class="scale-mark" style="--at: 50%"></div><div class="scale-dot"></div></div>' +
        '<div class="scale-ticks"><span>← ' + esc(d.negative_side) + "</span><span>boundary</span><span>" +
        esc(d.positive_side) + " →</span></div></div>" +
        '<p class="result-note">' +
        (Math.abs(s) < 1
          ? "Close to the boundary: small changes to the measurements could flip this result."
          : "Well clear of the decision boundary, so the model is fairly decisive here.") +
        " The score is the distance from the support vector machine’s boundary; values between −1 and +1 are inside its margin.</p>";
    }
    return html;
  }

  var emptyHTML = {};

  Array.prototype.slice.call(document.querySelectorAll("form.entry")).forEach(function (form) {
    var slug = form.dataset.disease;
    var d = DISEASES[slug];
    var samples = JSON.parse(form.dataset.samples || "{}");
    var section = form.closest("[data-screen]");
    var panel = section.querySelector(".result");
    var body = panel.querySelector(".result-body");
    var summary = form.querySelector(".error-summary");
    var submit = form.querySelector('button[type="submit"]');
    var submitText = submit.textContent;

    form.noValidate = true; // the API validates and explains every field
    emptyHTML[slug] = panel.dataset.state === "empty" ? body.innerHTML : null;

    function fieldEl(name) { return form.querySelector('[data-field="' + name + '"]'); }

    function setFieldError(name, msg) {
      var f = fieldEl(name);
      if (!f) return;
      var input = f.querySelector("input, select");
      f.querySelector(".field-error").textContent = msg || "";
      f.classList.toggle("has-error", !!msg);
      if (msg) input.setAttribute("aria-invalid", "true");
      else input.removeAttribute("aria-invalid");
    }

    function clearErrors() {
      summary.hidden = true;
      summary.querySelector("p").textContent = "";
      Array.prototype.forEach.call(form.querySelectorAll(".field"), function (f) {
        setFieldError(f.dataset.field, "");
      });
    }

    function showEmpty() {
      if (emptyHTML[slug] === null) {
        emptyHTML[slug] =
          '<div class="empty">' + icon("clipboard").replace('class="icon"', 'class="icon icon--lg"') +
          '<p class="empty-title">No prediction yet</p><p>Enter the measurements or load a sample, then choose <strong>Run prediction</strong>. The result appears here.</p></div>';
      }
      body.innerHTML = emptyHTML[slug];
      panel.dataset.state = "empty";
    }

    function fill(values) {
      Object.keys(values).forEach(function (name) {
        var el = form.elements[name];
        if (el) el.value = String(values[name]);
      });
    }

    // Sample and clear buttons
    Array.prototype.forEach.call(form.querySelectorAll("[data-sample]"), function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        clearErrors();
        var which = a.dataset.sample;
        if (which === "clear") {
          Array.prototype.forEach.call(form.elements, function (el) {
            if (el.name) el.value = "";
          });
          showEmpty();
        } else {
          fill(samples[which] || {});
        }
      });
    });

    form.addEventListener("input", function (e) {
      if (e.target.name) setFieldError(e.target.name, "");
    });
    form.addEventListener("change", function (e) {
      if (e.target.name) setFieldError(e.target.name, "");
    });

    function revealResult() {
      var rect = panel.getBoundingClientRect();
      if (rect.top < 0 || rect.top > window.innerHeight - 120) {
        panel.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
      }
      var h = panel.querySelector(".result-headline");
      if (h) h.focus({ preventScroll: true });
    }

    form.addEventListener("submit", function (e) {
      if (!window.fetch) return; // let the browser POST the form
      e.preventDefault();
      clearErrors();
      submit.disabled = true;
      submit.textContent = "Running…";
      panel.setAttribute("aria-busy", "true");

      fetch("/api/predict/" + slug, { method: "POST", body: new FormData(form) })
        .then(function (res) {
          return res.json().then(function (data) { return { ok: res.ok, status: res.status, data: data }; });
        })
        .then(function (r) {
          if (r.ok) {
            body.innerHTML = resultHTML(d, r.data);
            panel.dataset.state = "result";
            body.classList.remove("is-fresh");
            void body.offsetWidth;
            body.classList.add("is-fresh");
            // Let the bar/dot animate from neutral to the value.
            var scale = body.querySelector(".scale");
            requestAnimationFrame(function () {
              requestAnimationFrame(function () { scale.style.setProperty("--pos", scale.dataset.pos); });
            });
            revealResult();
          } else if (r.status === 400) {
            var fields = r.data.fields || {};
            Object.keys(fields).forEach(function (name) { setFieldError(name, fields[name]); });
            summary.querySelector("p").textContent = r.data.error || "Please check the highlighted fields.";
            summary.hidden = false;
            var first = form.querySelector('[aria-invalid="true"]');
            summary.scrollIntoView({ block: "center" });
            (first || summary).focus({ preventScroll: true });
          } else {
            throw new Error("HTTP " + r.status);
          }
        })
        .catch(function () {
          // Network or server trouble: fall back to the classic form POST.
          form.submit();
        })
        .then(function () {
          submit.disabled = false;
          submit.textContent = submitText;
          panel.removeAttribute("aria-busy");
        });
    });
  });
})();
