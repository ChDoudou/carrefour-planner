const test = require("node:test");
const assert = require("node:assert/strict");
const html = require("node:fs").readFileSync(require.resolve("../index.html"), "utf8");
const source = html.slice(html.indexOf("function normaliserIngredientsRecette("),
  html.indexOf("function trouverPromosPourIngredient("));
const { lire, choisir, resoudre } = new Function("trouverPromosPourIngredient", source + `
  return { lire: normaliserIngredientsRecette, choisir: definirPromo, resoudre: obtenirPromoSelectionnee };
`)(() => offres);
const doux = { id: 1, libelle_brut: "Beurre doux — 250 g" };
const sale = { id: 2, libelle_brut: "Beurre demi-sel — 250 g" };
let offres;
test.beforeEach(() => { offres = [doux, sale]; });

test("Les chaînes et les indices zéro historiques restent automatiques", () => {
  for (const item of lire(["beurre", { nom: "beurre", promoIndex: 0 }])) {
    assert.equal(resoudre(item).promo, offres[0]);
    offres.reverse();
    assert.equal(resoudre(item).promo, offres[0]);
  }
});

test("La sélection retrouve le produit avec le prix courant malgré un nouvel ordre et un nouvel identifiant", () => {
  const item = { nom: "beurre", quantite: "25 g" };
  choisir(item, sale);
  const [relue] = lire(JSON.parse(JSON.stringify([item])));
  const nouvelle = { id: 7, libelle_brut: "BEURRE  demi-sel — 250 g", prix_promo: "2 €" };
  offres = [nouvelle, doux];
  assert.equal(resoudre(relue).promo, nouvelle);
  offres = [doux, nouvelle];
  assert.equal(resoudre(relue).promo, nouvelle);
});

test("Une disparition ou un autre format laisse la quantité sans promotion jusqu'au retour du produit", () => {
  const item = { nom: "beurre", quantite: "25 g" };
  choisir(item, doux);
  for (offres of [[], [sale], [{ ...doux, libelle_brut: "Beurre doux — 500 g" }]]) {
    assert.equal(resoudre(item).promo, null);
    assert.equal(resoudre(item).aRevoir, true);
    assert.equal(item.quantite, "25 g");
  }
  offres = [sale, doux];
  assert.equal(resoudre(item).promo, doux);
});

test("Un ancien choix par position ne sélectionne aucun autre produit", () => {
  for (const promoIndex of [1, 42]) {
    const item = { nom: "beurre", promoIndex };
    assert.equal(resoudre(item).promo, null);
    assert.equal(resoudre(item).aRevoir, true);
  }
});

test("Ignorer puis revenir au choix automatique efface le produit mémorisé", () => {
  const item = { nom: "beurre" };
  choisir(item, sale);
  choisir(item, "ignorer");
  assert.equal(item.promoIndex, -1);
  assert.equal(resoudre(lire([item])[0]).promo, null);
  choisir(item, "auto");
  assert.equal(item.promoLibelle, undefined);
  assert.equal(resoudre(item).promo, doux);
});
