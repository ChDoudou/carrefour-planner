const test = require("node:test");
const assert = require("node:assert/strict");
const html = require("node:fs").readFileSync(require.resolve("../index.html"), "utf8");
const source = html.slice(html.indexOf("async function chargerCatalogue()"), html.indexOf("async function initialiser()"));
const charger = new Function("db", source + "\nreturn chargerCatalogue()");

async function verifier(total, limite, modifier, attendu, incomplet) {
  const appels = [];
  const resultat = await charger({
    from(table) {
      const requete = { table, tri: [] };
      appels.push(requete);
      return {
        select(_, options) { requete.count = options.count; return this; },
        order(col, options) { requete.tri.push([col, options.ascending]); return this; },
        range(debut, fin) {
          requete.plage = [debut, fin];
          const length = Math.min(limite, fin - debut + 1, total - debut);
          const data = Array.from({ length }, (_, i) => ({ id: debut + i, rayon: "Épicerie" }));
          const page = { data, count: total };
          if (modifier) modifier(page, debut);
          return page;
        }
      };
    }
  });
  appels.forEach((appel, i) => {
    const debut = i * Math.min(limite, 1000);
    assert.deepEqual(appel, { table: "promos_semaine", count: "exact",
      tri: [["rayon", true], ["id", true]], plage: [debut, debut + 999] });
  });
  assert.equal(resultat.incomplet, incomplet);
  assert.deepEqual(resultat.offres.map(o => o.id), Array.from({ length: attendu }, (_, i) => i));
  if (!incomplet) assert.equal(appels.length, Math.max(1, Math.ceil(total / limite)));
}

for (const n of [0, 1000, 2006, 3501]) {
  test("Catalogue de " + n + " offres", () => verifier(n, 1000, null, n, false));
}
test("Plafond serveur inférieur à 1 000", () => verifier(2006, 300, null, 2006, false));
test("Erreur initiale", () => verifier(2006, 1000, p => p.error = true, 0, true));
for (const [nom, modifier] of [
  ["Erreur Supabase", p => p.error = true],
  ["Coupure réseau", () => { throw Error("hors ligne"); }],
  ["Total modifié", p => p.count++],
  ["Total absent", p => p.count = null],
  ["Page vide prématurée", p => p.data = []]
]) {
  test(nom + " en deuxième page", () => verifier(2006, 1000, (p, i) => i && modifier(p), 1000, true));
}
test("Doublon entre pages", () => verifier(2006, 1000, (p, i) => {
  if (i) p.data[999].id = 0;
}, 1999, true));
