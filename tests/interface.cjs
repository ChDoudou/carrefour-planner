const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const { createHash } = require("node:crypto");
const { chromium } = require(process.env.PW || "playwright");
const tailwind = fs.readFileSync(process.env.TAILWIND_JS || "web/etape22/tailwind.js");
assert.equal(createHash("sha256").update(tailwind).digest("hex"),
  "176e894661aa9cdc9a5cba6c720044cbbf7b8bd80d1c9a142a7c24b1b6c50d15");

// Ce code est injecté uniquement dans les contextes de test.
function simulerServices() {
  const repas = { "Mardi - Midi": "1" };
  const recettes = [{ id: "1", nom: "Lentilles maison", ingredients: [
    { nom: "lentille", quantite: "250 g" }, { nom: "saucisse", quantite: "4" }, "carotte"
  ] }];
  const tables = {
    recettes,
    planning_semaine: [{ creneau: "Mardi - Midi", recette_id: "1" }],
    promos_semaine: Array.from({ length: 2006 }, (_, id) => ({
      id: id + 1, rayon: id === 0 ? "Charcuterie" : "Épicerie",
      libelle_brut: id === 0 ? "Saucisses de Montbéliard" : id === 2005 ? "Lentilles vertes" : "Riz basmati " + id,
      mot_cle_matching: id === 0 ? "saucisse" : id === 2005 ? "lentille" : "riz",
      prix_promo: "2 €", type_remise: "-20 %", date_fin: "2099-01-01"
    }))
  };
  window.supabase = { createClient: () => ({
    auth: {
      getSession: async () => ({ data: { session: { user: { id: "test" } } } }),
      onAuthStateChange() {}
    },
    async rpc(nom, args) {
      if (nom === "acces_familial") return { data: true };
      if (nom !== "synchroniser_famille") throw Error("RPC inattendue");
      if (window.panne || !navigator.onLine) return { error: true };
      return { data: { etat: await window.fusion(args), recettes, repas } };
    },
    from(table) {
      const lignes = tables[table];
      if (!lignes) throw Error("Table inattendue");
      return {
        select() { return this; }, order() { return this; },
        range(a, b) {
          if (a === 1000 && location.search === "?partiel") return { error: true };
          return { data: lignes.slice(a, b + 1), count: lignes.length };
        },
        then(resolve) { resolve({ data: structuredClone(lignes) }); }
      };
    }
  }) };
  Object.defineProperty(navigator, "clipboard", { value: { writeText: async texte => window.copie = texte } });
  window.fetch = async url => {
    if (!url.endsWith("/import-recette")) throw Error("Requête inattendue");
    return Response.json({ brouillon: { nom: "Essai", ingredients: [{ nom: "riz", quantite: "200 g" }] } });
  };
}

let browser;
test.before(async () => { browser = await chromium.launch(); });
test.after(async () => { await browser?.close(); });

async function ouvrir(t, largeur, famille = {}, suffixe = "") {
  const mobile = largeur < 640;
  const page = await browser.newPage({ viewport: { width: largeur, height: 820 },
    isMobile: mobile, hasTouch: mobile, serviceWorkers: "block" });
  const erreurs = [];
  t.after(async () => { await page.close(); assert.deepEqual(erreurs, []); });
  page.on("pageerror", e => erreurs.push(e.message));
  page.setDefaultTimeout(8000);
  await page.exposeFunction("fusion", ({ amorce, changements }) =>
    Object.assign(famille, { ...amorce, ...famille, ...changements }));
  // Aucune requête HTTP du navigateur ne quitte le simulateur.
  await page.context().route("**/*", route => {
    const url = new URL(route.request().url());
    const fichier = url.pathname.slice(1) || "index.html";
    if (url.origin === "http://localhost" &&
        ["index.html","theme.css","theme.js","moteur_local.js","ingredients.js","outils-courses.js"].includes(fichier))
      return route.fulfill({ path: fichier });
    if (url.hostname === "cdn.tailwindcss.com")
      return route.fulfill({ body: tailwind, contentType: "application/javascript" });
    if (url.hostname === "cdn.jsdelivr.net")
      return route.fulfill({ body: "(" + simulerServices.toString() + ")()", contentType: "application/javascript" });
    return route.abort();
  });
  await page.goto("http://localhost/" + suffixe);
  await page.waitForSelector('#synchro[data-etat="ok"]');
  return page;
}

for (const largeur of [360, 1440]) {
  test("Parcours des cinq onglets à " + largeur + " px", async t => {
    const p = await ouvrir(t, largeur);
    const clic = s => p.locator(s).first()[largeur < 640 ? "tap" : "click"]();
    assert.equal(await p.evaluate(() => toutesLesPromos.length), 2006);
    assert.equal(await p.isVisible("#alerte-catalogue"), false);
    for (const onglet of ["accueil", "promos", "recettes", "planning", "liste"]) {
      await clic("#tab-" + onglet);
      await p.waitForSelector("#vue-" + onglet);
      assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), onglet);
      if (onglet === "promos") {
        await p.selectOption("#filtre-rayon", "Charcuterie");
        await p.locator("#grille-promos h3").first().waitFor();
        assert.equal(await p.locator("#grille-promos h3").count(), 1);
        await p.selectOption("#filtre-rayon", { index: 0 });
        await p.fill("#recherche", "lentilles");
        await p.locator("#grille-promos").getByText(/Lentilles vertes/).first().waitFor();
      }
      if (onglet === "recettes") {
        await clic("[onclick^=chargerRecettePourEdition]");
        await clic('button:has-text("Garder ce produit")');
        assert.equal(await p.evaluate(() => ingredientsBrouillon[0].promoLibelle), "Lentilles vertes");
        await clic("#btn-annuler-edition");
        if (largeur < 640) await clic("#ouvrir-form");
        await p.fill("#url-recette", "https://www.marmiton.org/recettes/recette_test_123.aspx");
        await clic("#btn-import-url");
        await p.waitForSelector("#annuler-import");
        assert.equal(await p.inputValue("#recette-nom"), "Essai");
        await clic("#annuler-import");
        if (!await p.isVisible("#saisie-ing")) await clic("#ouvrir-form");
        await p.fill("#saisie-ing", "lentill");
        await clic("#suggestions-ing button");
        assert.equal(await p.evaluate(() => ingredientsBrouillon[0].nom), "lentille");
      }
      if (onglet === "planning") {
        await clic(".ouvrir-choix");
        await p.fill("#recherche-plat", "saucisse");
        await p.locator(".prendre").first().waitFor();
        assert.match(await p.innerText("#resultats-plats"), /Lentilles maison/);
        await clic('#choix-plat [aria-label="Fermer"]');
      }
      if (onglet === "liste") {
        await clic("#copier-liste");
        await p.waitForFunction(() => window.copie);
        assert.match(await p.evaluate(() => window.copie), /carotte/i);
        assert.match(await p.evaluate(() => window.copie), /Montbéliard/);
      }
    }
  });
}

test("Une page manquante déclenche une alerte sans perdre le planning", async t => {
  const p = await ouvrir(t, 360, {}, "?partiel");
  assert(await p.isVisible("#alerte-catalogue"));
  assert.equal(await p.evaluate(() => toutesLesPromos.length), 1000);
  assert.equal(await p.evaluate(() => planning["Mardi - Midi"]), "1");
});

test("Deux appareils conservent leurs ajouts après une coupure et une erreur serveur", async t => {
  const famille = {};
  const a = await ouvrir(t, 360, famille);
  const b = await ouvrir(t, 1440, famille);
  await a.context().setOffline(true);
  await a.waitForSelector('#synchro[data-etat="hors-ligne"]');
  await a.evaluate(() => ajouterArticle("Lait", "libres"));
  await a.waitForFunction(() => !!localStorage.carrefour_attente);
  await b.evaluate(() => ajouterArticle("Pain", "libres"));
  await b.waitForFunction(() => !localStorage.carrefour_attente);
  assert.equal(famille["libre:pain"], "Pain");
  assert.equal(famille["libre:lait"], undefined);
  await a.evaluate(() => window.panne = true);
  await a.context().setOffline(false);
  await a.waitForSelector('#synchro[data-etat="erreur"]');
  assert(await a.evaluate(() => !!localStorage.carrefour_attente));
  await a.reload();
  await a.waitForSelector('#synchro[data-etat="ok"]');
  await b.evaluate(() => synchroniser());
  for (const p of [a,b]) {
    assert.deepEqual(await p.evaluate(() => [...articles.libres].sort()), ["Lait", "Pain"]);
    assert.equal(await p.evaluate(() => localStorage.getItem("carrefour_attente")), null);
  }
});
