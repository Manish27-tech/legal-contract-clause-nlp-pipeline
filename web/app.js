const state = { info: null };

const $ = (id) => document.getElementById(id);

function formatPercent(value) {
  return `${(value * 100).toFixed(1)}%`;
}

function setError(message) {
  const box = $("error");
  if (!message) {
    box.classList.add("hidden");
    box.textContent = "";
    return;
  }
  box.textContent = message;
  box.classList.remove("hidden");
}

function updateCount() {
  $("char-count").textContent = `${$("text").value.length} / 12000`;
  $("identify").disabled = $("text").value.trim().length < 12;
}

async function loadInfo() {
  try {
    const response = await fetch("/api/model");
    if (!response.ok) throw new Error("model info unavailable");
    state.info = await response.json();
    $("model-name").textContent = state.info.best_model.replaceAll("_", " ");
    const metrics = state.info.metrics || {};
    const entries = [
      ["accuracy", metrics.accuracy],
      ["macro F1", metrics.macro_f1],
      ["ROC AUC", metrics.roc_auc],
      ["clauses", Object.keys(state.info.clauses || {}).length || null],
    ].filter(([, value]) => typeof value === "number");
    $("metrics").innerHTML = entries
      .map(([label, value]) => {
        const shown = Number.isInteger(value) ? String(value) : value.toFixed(3);
        return `<div class="metric"><span>${label}</span><strong>${shown}</strong></div>`;
      })
      .join("");
    renderExamples(state.info.examples || []);
  } catch (error) {
    $("model-name").textContent = "model offline";
    setError(`Could not load model info: ${error.message}`);
  }
}

function renderExamples(examples) {
  const container = $("examples");
  container.innerHTML = "";
  examples.slice(0, 6).forEach((example) => {
    const button = document.createElement("button");
    button.className = "example";
    button.type = "button";
    button.innerHTML = `<b>${example.verdict}</b>${example.profile.text}`;
    button.addEventListener("click", () => {
      $("text").value = example.profile.text;
      updateCount();
      routeText();
    });
    container.appendChild(button);
  });
}

function clauseName(code) {
  const clauses = (state.info && state.info.clauses) || {};
  return clauses[code] || code;
}

function renderBars(probabilities) {
  const rows = Object.entries(probabilities).sort((a, b) => b[1] - a[1]);
  $("probability-bars").innerHTML = rows
    .map(
      ([code, value], index) => `
        <div class="bar-row${index === 0 ? " top" : ""}">
          <span>${clauseName(code)}</span>
          <div class="bar-track"><div class="bar-fill" style="width:${Math.max(value * 100, 2)}%"></div></div>
          <span class="bar-value">${value.toFixed(3)}</span>
        </div>`
    )
    .join("");
}

function renderTokens(tokens) {
  if (!tokens.length) {
    $("tokens").innerHTML = '<span class="muted small">No word evidence for this excerpt.</span>';
    return;
  }
  $("tokens").innerHTML = tokens
    .map((item) => `<span class="token">${item.token} <em>${item.weight.toFixed(2)}</em></span>`)
    .join("");
}

function renderDiagnostics(values) {
  const labels = {
    word_count: "words",
    sentence_count: "sentences",
    defined_term_count: "defined terms",
    obligation_count: "obligations",
    monetary_amount_count: "payment amounts",
    cross_reference_count: "cross-references",
  };
  $("diagnostics").innerHTML = Object.entries(labels)
    .filter(([key]) => key in values)
    .map(([key, label]) => {
      const value = values[key];
      const text = Number.isInteger(value) ? String(value) : Number(value).toFixed(3);
      return `<dt>${label}</dt><dd>${text}</dd>`;
    })
    .join("");
}

function renderFlags(flags) {
  if (!flags || !flags.length) {
    $("flags").innerHTML = '<span class="muted small">No distinctive contract markers.</span>';
    return;
  }
  $("flags").innerHTML = flags
    .map((flag) => `<span class="flag">${flag}</span>`)
    .join("");
}

function renderResult(result) {
  $("result-panel").classList.remove("hidden");
  $("clause-code").textContent = result.code;
  $("verdict-label").textContent = result.clause;
  $("confidence-value").textContent = formatPercent(result.confidence);
  $("verdict-pill").textContent = result.confidence_band;
  $("verdict-copy").textContent =
    `The excerpt reads as a ${result.clause} clause at ${formatPercent(result.confidence)} confidence — a ${result.confidence_band} band result. ` +
    `Scores are directional evidence on synthetic data, not a legal recommendation.`;
  renderBars(result.probabilities);
  renderTokens(result.top_tokens || []);
  renderDiagnostics(result.text_stats || {});
  renderFlags(result.profile_flags || []);
}

async function routeText() {
  const text = $("text").value.trim();
  if (text.length < 12) return;
  const button = $("identify");
  button.disabled = true;
  button.firstChild.textContent = "Classifying ";
  setError("");
  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!response.ok) {
      const payload = await response.json().catch(() => ({}));
      throw new Error(payload.detail || `request failed (${response.status})`);
    }
    renderResult(await response.json());
  } catch (error) {
    setError(typeof error.message === "string" ? error.message : "Classification failed");
  } finally {
    button.firstChild.textContent = "Classify clause ";
    button.disabled = false;
    updateCount();
  }
}

$("text").addEventListener("input", updateCount);
$("identify").addEventListener("click", routeText);
$("text").addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") routeText();
});

updateCount();
loadInfo();
