// Har page par chalne wali chhoti cheezein
(function () {
  // "Dikhayein / Chhupayein" password button
  document.querySelectorAll("[data-pw-toggle]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.getElementById(btn.dataset.pwToggle);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      btn.textContent = show ? "Chhupayein" : "Dikhayein";
      btn.setAttribute("aria-pressed", String(show));
    });
  });
})();
