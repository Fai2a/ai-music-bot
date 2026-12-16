// Music banane wale page ki JavaScript
(function () {
  const form = document.getElementById("music-form");
  const btn = document.getElementById("generate-btn");
  const errorBox = document.getElementById("form-error");
  const loading = document.getElementById("loading");
  const result = document.getElementById("result");
  const checkboxes = form.querySelectorAll('input[name="instruments"]');

  // Instruments: zyada se zyada MAX chune ja sakte hain
  function updateChips() {
    const count = form.querySelectorAll('input[name="instruments"]:checked').length;
    document.getElementById("inst-count").textContent = count;
    checkboxes.forEach((cb) => {
      cb.disabled = !cb.checked && count >= window.MAX_INSTRUMENTS;
      cb.parentElement.classList.toggle("selected", cb.checked);
    });
  }
  checkboxes.forEach((cb) => cb.addEventListener("change", updateChips));

  // Sliders aur text box ke saath numbers update karo
  function bindLabel(name, labelId, fn) {
    const el = form.elements[name];
    const label = document.getElementById(labelId);
    const update = () => (label.textContent = fn(el));
    el.addEventListener("input", update);
    update();
  }
  bindLabel("bpm", "bpm-val", (el) => el.value);
  bindLabel("seconds", "sec-val", (el) => el.value);
  bindLabel("extra", "extra-count", (el) => el.value.length);

  function showError(msg) {
    errorBox.textContent = msg;
    errorBox.hidden = !msg;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    showError("");

    const instruments = Array.from(checkboxes).filter((cb) => cb.checked).map((cb) => cb.value);
    if (instruments.length === 0) {
      showError("Kam se kam 1 instrument chunein.");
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
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      });
      const json = await response.json().catch(() => ({}));
      if (!response.ok) {
        showError(json.error || "Kuch ghalat ho gaya. Dobara koshish karein.");
        return;
      }
      document.getElementById("player").src = json.url;
      document.getElementById("download").href = json.url + "?download=1";
      document.getElementById("prompt-text").textContent = json.prompt;
      result.hidden = false;
      result.scrollIntoView({ behavior: "smooth" });
    } catch (e) {
      showError("Server tak pohanch nahi ho saki. Kya app chal raha hai?");
    } finally {
      btn.disabled = false;
      loading.hidden = true;
    }
  });

  updateChips();
})();
