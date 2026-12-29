const assert = require("node:assert/strict");
const {reconnaitre,analyser} = require("../ingredients.js");
for (const [mot,type] of Object.entries({
  "blancs de poulet":"poulet", "Aiguillettes de poulet":"poulet", "Jambon de dinde":"dinde",
  "pommes de terre":"pommeDeTerre", "pâte feuilletée":"", "pâtes":"pates",
  "lait de coco":"vegetal", "steak végétal":"vegetal", "bouillon de poulet":"animal",
  "saumon fumé":"poisson", "thon au naturel":"poisson", "bœuf haché":"boeuf",
  "sauce au saumon":"", "tomates farcies":"", "riz au poulet":""
})) assert.equal(reconnaitre(mot),type,mot);
const plat = (nom,...ingredients) => ({nom,id:1,ings:ingredients.map(nom=>({nom}))});
const verifier = r => analyser(r,new Map(),new Map());
assert.equal(verifier(plat("Pâtes","pâtes","tomates")).vegetal,true);
for (const r of [plat("Vide"),plat("Poulet","riz"),plat("Soupe","bouillon de poulet"),plat("Riz","riz","mystère")])
  assert.equal(verifier(r).vegetal,false);
assert.deepEqual(verifier(plat("Soupe","bouillon de poulet")).groupes,[]);
const r = plat("Essai","mystère");
const choix = new Map([["mystere","legume"]]);
const valide = new Map([["1",analyser(r,choix,new Map()).signature]]);
assert.equal(analyser(r,choix,valide).statut,"Confirmé");
assert.equal(analyser(r,new Map(),valide).statut,"À vérifier");
assert.equal(analyser(plat("Essai","mystère","sel"),choix,valide).statut,"Automatique");
assert.equal(analyser(plat("Autre","mystère"),choix,valide).vegetal,true);
