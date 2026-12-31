const test = require("node:test");
const assert = require("node:assert/strict");
const moteur = require("../moteur_local.js");
const catalogue = moteur.preparer([
  "Pâte feuilletée pure beurre", "Pâtes feuilletées bio", "Pâte brisée",
  "Pâtes à pizza", "Pâtes spaghetti", "Pâte à tartiner", "Mini feuilletés",
  "Saucisses de Montbéliard", "Saucisse sèche pur porc", "Saucisses séchées",
  "Saucisse apéro", "Saucisses cocktail", "Saucisses aux lentilles"
].map((libelle_brut, id) => ({ libelle_brut, id })));

for (const [requete, attendus] of Object.entries({
  "rouleau pâte feuilletée": [0, 1],
  "rouleaux de pâtes feuilletées": [0, 1],
  "rouleau de pate feuilletee pure beurre": [0],
  "rouleau de pâte brisée": [2],
  "rouleaux de pâte à pizza": [3],
  "pâtes": [4],
  "rouleau de printemps": [],
  "saucisse": [7],
  "saucisses sèches": [8],
  "saucisse séchée": [9],
  "saucisse apéro": [10],
  "saucisses cocktail": [11]
})) {
  test(requete, () => {
    assert.deepEqual(catalogue.rechercher(requete).exacts.map(p => p.id), attendus);
  });
}
