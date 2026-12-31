// Banc d'essai hors ligne, avec et sans le chargeur CommonJS.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const moteur = require("./moteur_local.js");
const navigateur = vm.createContext({});
vm.runInContext(fs.readFileSync(require.resolve("./moteur_local.js"),"utf8"), navigateur);
const {produits, requetes} = JSON.parse(fs.readFileSync(0,"utf8"));
function evaluer(api) {
    const index = api.preparer(produits);
    const classes = index.catalogue.map(p=>[p.ean,p.mot_cle_matching,p.rayon,p.decision]);
    const recherches = {};
    for (const q of requetes) {
        const {exacts,alternatives} = index.rechercher(q);
        recherches[q] = [exacts,alternatives].map(l=>l.map(p=>p.ean));
    }
    return JSON.stringify({classes,recherches});
}
const resultat = evaluer(moteur);
assert.equal(resultat,evaluer(navigateur.MoteurLocal));
const temoins = [
    {libelle_brut:"Curry thaï lentilles coco"},
    {libelle_brut:"Curry en poudre"},
    {libelle_brut:"Curry doux",statut:"exclu"},
    {libelle_brut:"Curry",statut:"à vérifier"},
    {libelle_brut:"Beurre de cacahuètes"},
    {libelle_brut:"Beurre demi-sel"},
    {libelle_brut:"Beurre gastronomique doux"},
    {libelle_brut:"Sucre vaniliné"},
    {libelle_brut:"Sucre vanillé"},
    {libelle_brut:"GRUYÈRE râpé"},
    {libelle_brut:"Pavé au poivre"},
    {libelle_brut:"Assortiment Italienne"},
    {libelle_brut:"Noix de coco râpée"}
];
const essai=moteur.preparer(temoins);
for(const [q,indices] of [["curry",[1]],["beurre",[5,6]],["beurre doux",[6]],
    ["sucre vanille",[8]],["gruyere",[9]],["noix",[]],["noix de coco",[12]],
    ["pavé au poivre",[]],["assortiment italien",[]],["",[]],["[",[]]]) {
    assert.deepEqual(essai.rechercher(q).exacts.map(p=>p.libelle_brut),indices.map(i=>temoins[i].libelle_brut));
}
assert.equal(essai.rechercher("sucre vanillé").alternatives[0].libelle_brut,"Sucre vaniliné");
assert(!("mot_cle_matching" in temoins[0]));
const laits = moteur.preparer(["non sucré","sucré chocolat","demi-écrémé sucré","sans sucre"]
    .map(t=>({libelle:"Lait concentré "+t})));
assert.equal(laits.rechercher("lait concentré sucré").exacts.length,1);
assert.equal(laits.rechercher("lait concentré").exacts.length,4);
process.stdout.write(resultat);
