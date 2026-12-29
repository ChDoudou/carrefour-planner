// Les deux vues partagent les préférences du téléphone, jamais les données du panier.
function creerOutilsCourses(redessiner) {
  const hote = document.getElementById("preferences-courses");
  const vue = hote.attachShadow({mode:"open"});
  vue.innerHTML = `
    <style>
      :host{display:block;margin-bottom:12px;color:var(--encre);font:14px/1.4 system-ui}
      summary,button,label{cursor:pointer;font:inherit;font-weight:600}
      summary,button{padding:10px 12px;color:var(--accent);border:0;border-radius:10px;background:var(--ton);min-height:44px;box-sizing:border-box}
      summary{line-height:24px}button:disabled{opacity:.35;cursor:default}
      details[open]{background:var(--surface);padding:8px;border:1px solid var(--ligne);border-radius:12px}
      label,.rayon{display:flex;align-items:center;gap:8px;padding:6px 0}
      input{width:22px;height:22px}span{flex:1;overflow-wrap:anywhere}
      .rayon{border-top:1px solid var(--ligne)}.rayon button{min-width:44px;font-size:18px}
      #undo{float:right;background:var(--accent);color:white;margin-left:6px}
      @media(max-width:639px){
        #undo{position:fixed;right:8px;bottom:calc(8px + env(safe-area-inset-bottom));z-index:27;width:100px;padding:8px}
        :host([data-navigation]) #undo{bottom:calc(var(--nav) + 8px)}
      }
      #etat{color:var(--second)}p{margin:8px 0}
    </style>
    <button id="undo" hidden>↶ Annuler</button>
    <details><summary>⚙ Réglages des courses</summary>
      <label><input type="checkbox">Garder l’écran allumé</label>
      <div id="etat" role="status"></div>
      <p><b>Parcours du magasin</b><br>Classe les rayons de ta liste sur cet appareil.</p>
      <div id="ordre"></div><button id="reset">Ordre par défaut</button>
    </details><div role="status" id="message"></div>`;
  const trouver = s => vue.querySelector(s);
  const undo = trouver("#undo"), ecran = trouver("input"), etat = trouver("#etat");
  const message = trouver("#message");
  let ordre = [], rayons = [], verrou, demande = false, actif = false;
  try {
    const noms = JSON.parse(localStorage.getItem("planner_rayons"));
    if (Array.isArray(noms)) ordre = [...new Set(noms.filter(n => typeof n === "string"))];
    ecran.checked = localStorage.getItem("planner_ecran") === "1";
  } catch { message.textContent = "Préférences indisponibles."; }
  function sauver(cle, valeur) {
    try { localStorage.setItem(cle, valeur); }
    catch { message.textContent = "Réglage temporaire · stockage indisponible"; }
  }
  function rang(nom) {
    const i = ordre.indexOf(nom);
    return i < 0 ? ordre.length : i;
  }
  function changer(noms) {
    ordre = noms;
    sauver("planner_rayons", JSON.stringify(ordre));
    redessiner();
  }
  trouver("#reset").onclick = () => changer([]);
  function classer(items) {
    const noms = [...new Set(items.map(it => it.rayon))].sort((a,b) => rang(a)-rang(b));
    if (JSON.stringify(noms) !== JSON.stringify(rayons)) {
      rayons = noms;
      const zone = trouver("#ordre");
      zone.replaceChildren();
      rayons.forEach((nom,i) => {
        const ligne = document.createElement("div");
        ligne.className = "rayon";
        const titre = document.createElement("span");
        titre.textContent = nom;
        ligne.append(titre);
        for (const sens of [-1,1]) {
          const btn = document.createElement("button");
          btn.textContent = sens < 0 ? "↑" : "↓";
          btn.setAttribute("aria-label", (sens < 0 ? "Monter " : "Descendre ")+nom);
          btn.disabled = i+sens < 0 || i+sens >= rayons.length;
          btn.onclick = () => {
            const tous = [...new Set([...ordre,...rayons])];
            const a = tous.indexOf(nom), b = tous.indexOf(rayons[i+sens]);
            [tous[a],tous[b]] = [tous[b],tous[a]];
            changer(tous);
            zone.children[i+sens]?.querySelector("button:not(:disabled)")?.focus();
          };
          ligne.append(btn);
        }
        zone.append(ligne);
      });
    }
    trouver("#reset").disabled = !ordre.length;
    return items.sort((a,b) => rang(a.rayon)-rang(b.rayon));
  }
  function voulu() { return actif && ecran.checked && !document.hidden; }
  async function veille() {
    if (!navigator.wakeLock) {
      ecran.disabled = true;
      etat.textContent = "Option indisponible dans ce navigateur.";
      return;
    }
    if (!voulu()) {
      const ancien = verrou;
      verrou = null;
      etat.textContent = "";
      if (ancien) await ancien.release().catch(() => {});
      return;
    }
    if (demande || verrou) return;
    demande = true;
    try {
      const prise = await navigator.wakeLock.request("screen");
      if (!voulu()) { await prise.release(); return; }
      verrou = prise;
      etat.textContent = "Écran maintenu allumé pendant les courses.";
      prise.addEventListener("release", () => {
        if (verrou !== prise) return;
        verrou = null;
        etat.textContent = "Maintien interrompu par l’appareil.";
      });
    } catch { etat.textContent = "L’appareil a refusé le maintien de l’écran."; }
    finally { demande = false; }
  }
  ecran.onchange = () => { sauver("planner_ecran", ecran.checked ? "1" : "0"); veille(); };
  document.addEventListener("visibilitychange", veille);
  window.addEventListener("pagehide", () => { actif = false; veille(); });
  window.addEventListener("pageshow", () => { actif = !!hote.getClientRects().length; veille(); });
  function retenir(action) {
    message.textContent = "";
    undo.hidden = !action;
    hote.toggleAttribute("data-annulation", !!action);
    undo.onclick = action && (() => {
      retenir(null);
      message.textContent = action() ? "Action annulée." : "Liste modifiée, annulation impossible.";
    });
  }
  return {classer, retenir, activer(valeur) { actif = valeur; veille(); }};
}
