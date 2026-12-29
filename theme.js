(() => {
  const cle = "planner_apparence";
  const systeme = matchMedia("(prefers-color-scheme: dark)");
  let choix = "auto";
  try { choix = localStorage.getItem(cle) || "auto"; } catch {}

  function appliquer() {
    const sombre = choix === "sombre" || (choix !== "clair" && systeme.matches);
    document.documentElement.dataset.theme = sombre ? "sombre" : "clair";
    document.querySelector('meta[name="theme-color"]').content = sombre ? "#161c29" : "#ffffff";
    document.querySelectorAll("#apparence input").forEach(i => i.checked = i.value === choix);
  }
  appliquer();
  systeme.addEventListener("change", appliquer);
  window.addEventListener("storage", e => {
    if (e.key === cle) { choix = e.newValue || "auto"; appliquer(); }
  });

  document.addEventListener("DOMContentLoaded", () => {
    const panneau = document.createElement("dialog");
    panneau.id = "apparence";
    panneau.setAttribute("aria-labelledby","titre-theme");
    panneau.innerHTML = `
      <form method="dialog">
        <h2 id="titre-theme">Apparence</h2>
        <label><input type="radio" name="theme" value="auto">Suivre le système</label>
        <label><input type="radio" name="theme" value="clair">Clair</label>
        <label><input type="radio" name="theme" value="sombre">Sombre</label>
        <p role="status">Sur cet appareil uniquement</p>
        <button>Fermer</button>
      </form>`;
    document.body.append(panneau);
    panneau.onchange = e => {
      choix = e.target.value;
      appliquer();
      try { localStorage.setItem(cle,choix); }
      catch { panneau.querySelector("p").textContent = "Préférence temporaire, stockage indisponible."; }
    };
    document.querySelectorAll(".theme").forEach(b => {
      b.setAttribute("aria-label","Apparence");
      b.title = "Apparence";
      b.innerHTML = '<svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path fill="currentColor" d="M12 3a9 9 0 0 0 0 18Z"/></svg>';
      b.onclick = () => panneau.showModal();
    });
    appliquer();
  });
})();
