// Studio page ki JavaScript
(function () {
  const form = document.getElementById("music-form");
  if (!form) return;

  const btn = document.getElementById("generate-btn");
  const errorBox = document.getElementById("form-error");
  const loading = document.getElementById("loading");
  const result = document.getElementById("result");
  const checkboxes = form.querySelectorAll('input[name="instruments"]');
  const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
  const $ = (id) => document.getElementById(id);

  function checkedLabel(name) {
    const el = form.querySelector(`input[name="${name}"]:checked`);
    return el ? el.dataset.label : "";
  }

  function formatSeconds(s) {
    s = Number(s);
    const m = Math.floor(s / 60);
    const r = s % 60;
    return m ? `${m}:${String(r).padStart(2, "0")} min` : `${s} sec`;
  }

  // Summary panel aur counters ko taaza rakho
  function refresh() {
    const chosen = Array.from(checkboxes).filter((cb) => cb.checked);
    $("inst-count").textContent = chosen.length;
    checkboxes.forEach((cb) => {
      cb.disabled = !cb.checked && chosen.length >= window.MAX_INSTRUMENTS;
    });

    const box = $("sum-inst");
    box.innerHTML = "";
    if (chosen.length === 0) {
      const empty = document.createElement("span");
      empty.className = "muted small";
      empty.textContent = "No instruments selected yet";
      box.appendChild(empty);
    } else {
      chosen.forEach((cb) => {
        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = cb.dataset.label;
        box.appendChild(tag);
      });
    }

    $("sum-mood").textContent = checkedLabel("mood");
    $("sum-style").textContent = checkedLabel("style");
    $("bpm-val").textContent = $("sum-bpm").textContent = form.elements.bpm.value;
    $("sec-val").textContent = form.elements.seconds.value;
    $("sum-sec").textContent = formatSeconds(form.elements.seconds.value);
    $("extra-count").textContent = form.elements.extra.value.length;
  }
  form.addEventListener("input", refresh);
  form.addEventListener("change", refresh);

  function showError(msg) {
    errorBox.textContent = msg;
    errorBox.hidden = !msg;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    showError("");

    const instruments = Array.from(checkboxes).filter((cb) => cb.checked).map((cb) => cb.value);
    if (instruments.length === 0) {
      showError("Please choose at least 1 instrument.");
      return;
    }

    const data = {
      instruments,
      mood: form.elements.mood.value,
      style: form.elements.style.value,
      bpm: Number(form.elements.bpm.value),
      seconds: Number(form.elements.seconds.value),
      extra: form.elements.extra.value,
    };

    btn.disabled = true;
    loading.hidden = false;
    result.hidden = true;

    try {
      const response = await fetch("/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
        body: JSON.stringify(data),
      });
      const json = await response.json().catch(() => ({}));
      if (response.status === 401) {
        window.location.href = "/login?next=/create";
        return;
      }
      if (!response.ok) {
        showError(json.error || "Something went wrong. Please try again.");
        return;
      }
      $("player").src = json.url;
      $("download").href = json.url + "?download=1";
      $("prompt-text").textContent = json.prompt;
      result.hidden = false;
      result.scrollIntoView({ behavior: "smooth", block: "nearest" });
    } catch (e) {
      showError("Could not reach the server. Is the app running?");
    } finally {
      btn.disabled = false;
      loading.hidden = true;
    }
  });

  refresh();
})();
