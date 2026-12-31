"""Comparaison hors ligne, par couple requête-EAN, sur un catalogue identique."""
import json
import subprocess
from classification_recettes import analyse, SORTIE, correspondances, enrichir, recherche_precisee

RECETTES = {
    "Poulet coco et riz": "poulet|lait de coco|carottes|oignons|ail|riz basmati",
    "Saumon aux herbes": "saumon|citron|herbes de Provence|huile d’olive|haricots verts",
    "Avocat au saumon fumé": "saumon fumé|avocat|crème fraîche|citron",
    "Quiche aux lardons": "lardons|pâte feuilletée|œufs|lait|emmental râpé",
    "Pizza tomate mozzarella": "sauce tomate|mozzarella|basilic|tomates séchées|huile d’olive",
    "Salade aux noix": "noix|moutarde|miel|vinaigre balsamique|huile d’olive",
    "Cookies cacahuète": "beurre|beurre de cacahuètes|pépites de chocolat|levure chimique|œufs",
    "Salade de fruits au coco": "fruit de la passion|kiwis|crème de coco|banane",
    "Soupe poireaux pommes de terre": "pommes de terre|poireaux|fleur de sel|beurre",
    "Riz aux Saint-Jacques": "noix de Saint-Jacques|riz rond|purée de tomates|concentré de tomate",
    "Crème vanillée": "sucre vanillé|lait concentré|lait|œufs",
    "Tartines chèvre jambon": "jambon cru|fromage de chèvre|miel",
    "Spaghetti au roquefort": "spaghetti|lardons fumés|roquefort",
    "Gâteau chocolat noisettes": "farine de blé|gousse de vanille|chocolat noir dessert|noisettes|œufs",
    "Pavé au citron": "pavé de saumon|citron jaune|beurre",
}


CONTROLE = {
    "Wok de crevettes et gambas": "crevettes|gambas|sauce soja|huile de sésame|vinaigre de riz|gingembre",
    "Lentilles à la truite": "lentilles vertes|échalotes|truite fumée|huile de colza",
    "Pois chiches aux épices": "pois chiches|cumin|paprika|tomates pelées|boulgour|courgettes",
    "Quinoa au thon": "quinoa|thon|olives noires|piment",
    "Petit déjeuner à l’avoine": "flocons d’avoine|pruneaux|cannelle|amandes effilées|fromage blanc|framboises",
}


FINAL = {
    "Tartiflette": "reblochon|lardons nature|poivre noir|ciboulette",
    "Riz safrané à la courge": "riz long|safran|curry|courge",
    "Rochers coco et marrons": "noix de coco râpée|sucre cristal|beurre doux|crème de marrons",
    "Croque au comté": "jambon cuit|comté|gruyère|lait demi-écrémé",
}


def charger(nom):
    return json.loads((SORTIE/nom).read_text(encoding="utf-8"))


def site(produits, requetes):
    programme = """
    const fs = require('fs'),vm = require('vm');
    const h = fs.readFileSync('index.html','utf8');
    const i=h.indexOf('function trouverPromosPourIngredient('),j=h.indexOf('function filtrerPromos(',i);
    if (i<0 || j<=i) throw Error('Fonction absente');
    const {articles,mots}=JSON.parse(fs.readFileSync(0,'utf8'));
    const contexte=vm.createContext({toutesLesPromos:articles});
    vm.runInContext(h.slice(i,j),contexte);
    const resultats={};
    for (const mot of mots) {
        contexte.mot=mot;
        resultats[mot]=vm.runInContext('trouverPromosPourIngredient(mot)',contexte,
            {timeout:3000}).map(p=>p.ean);
    }
    console.log(JSON.stringify(resultats));
    """
    entree = dict(articles=[dict(ean=p["ean"],libelle_brut=p["libelle"],
                  mot_cle_matching=p["mot_cle_matching"]) for p in produits], mots=list(requetes))
    return json.loads(subprocess.check_output(["node","-e",programme],
                      input=json.dumps(entree).encode(),cwd=SORTIE.parents[1]))


def noter(attendus, obtenus, mots):
    vrais = faux = manques = 0
    for mot in mots:
        ref, test = set(attendus[mot]), set(obtenus[mot])
        vrais += len(ref & test)
        faux += len(test-ref)
        manques += len(ref-test)
    def taux(n,d):
        return f"{n/d:.1%}".replace(".",",") if d else "—"
    return [vrais, faux, manques, taux(vrais,vrais+faux), taux(vrais,vrais+manques),
            taux(2*vrais,2*vrais+faux+manques)]


def mesurer():
    attendu = charger("attendus.json")
    avant = charger("temoin19.json")["produits"]
    apres = analyse()
    assert [(p["ean"],p["libelle"],p["statut"]) for p in avant] == [
        (p["ean"],p["libelle"],p["statut"]) for p in apres]
    retenus = [p for p in apres if p["statut"]=="retenu"]
    noms = {p["ean"]:p["libelle"] for p in retenus}
    requetes = {k:v.split("|") for k,v in (RECETTES | CONTROLE | FINAL).items()}
    final = set("|".join(FINAL.values()).split("|"))
    validation = set("|".join(CONTROLE.values()).split("|"))
    reglage = set("|".join(RECETTES.values()).split("|"))
    assert validation.isdisjoint(reglage)
    assert final.isdisjoint(reglage | validation)
    assert set(attendu)==set().union(*requetes.values())
    assert all(set(ids)<=noms.keys() for ids in attendu.values())
    essais = {"Étape 19 + recherche du site":site([p for p in avant if p["statut"]=="retenu"], attendu),
              "Nouveau dictionnaire + recherche du site":site(retenus,attendu),
              "Nouveau dictionnaire + recherche locale":{k:correspondances(k,retenus) for k in attendu}}
    tableau = ["| Essai | Corrects | Faux positifs | Manqués | Précision | Rappel | F1 |",
               "|---|---:|---:|---:|---:|---:|---:|"]
    def ligne(titre,test,mots):
        return "| "+" | ".join(map(str,[titre,*noter(attendu,test,mots)]))+" |"
    seconde = [enrichir(p) for p in apres]
    anciens_ecarts = [(a,b) for a,b in zip(avant,seconde) if a.get("accord_rayon") is False]
    persistants = [(a,b) for a,b in anciens_ecarts if a["historique"][0][1] != b["rayon"]]
    changements = sum(a["mot_cle_matching"] != b["mot_cle_matching"] for a,b in zip(avant,seconde))
    selection = [p for p in seconde if p["statut"]=="retenu"]
    essais["Variante après examen des erreurs"] = {k:recherche_precisee(k,selection) for k in attendu}
    (SORTIE/"variante.json").write_text(json.dumps(seconde,ensure_ascii=False,indent=2),encoding="utf-8")
    bilan = [ligne(k,t,attendu) for k,t in essais.items()]
    print("\n".join(bilan))
    controle = [ligne(k,t,validation) for k,t in essais.items()]
    print("\n".join(controle))
    reserve = [ligne(k,t,final) for k,t in essais.items()]
    print("\n".join(reserve))
    test = list(essais.values())[-1]
    erreurs = []
    for mot, refs in attendu.items():
        for type_erreur, codes in [("manqué",set(refs)-set(test[mot])),("faux positif",set(test[mot])-set(refs))]:
            erreurs.extend(f"- {mot} · {type_erreur} · {code} · {noms[code]}" for code in sorted(codes))
    sans = [p for p in apres if p["decision"]=="sans règle"]
    texte = ["# Correspondances sur des recettes de test", "",
             f"{len(requetes)} recettes construites pour cet essai, {len(attendu)} requêtes distinctes, "
             f"{len(noms)} produits retenus. Référence manuelle de {sum(map(len,attendu.values()))} couples ingrédient–EAN. "
             f"{sum(not v for v in attendu.values())} requêtes n’ont aucune offre attendue.",
             "", "Les requêtes partagées sont comptées une seule fois dans le total. La précision mesure "
             "la part correcte des propositions, le rappel la part des produits attendus retrouvés. "
             "Un tiret indique un dénominateur nul. Les recettes listent les seuls ingrédients testés.",
             "", "Le catalogue a servi à la mise au point. Ces scores ne prédisent pas ceux des prochaines promotions. "
             "La référence repose sur la lecture des titres, sans validation externe. Une préparation ne remplace "
             "pas un ingrédient brut. Les produits aromatisés d’une même catégorie sont admis pour une demande générique.",
             "", "## Contrôle final sur quatre recettes supplémentaires", "",
             "Les 16 requêtes des quatre dernières recettes ont été sélectionnées après le dernier changement "
             "de règles. Les produits proviennent toujours du même catalogue. Ce petit échantillon ne "
             "constitue pas une validation externe.", "", *tableau,*reserve,
             "", "## Premier contrôle après réglage", "",
             "Les recettes 16 à 20 utilisent 26 requêtes distinctes de celles des 15 premières. "
             "Les trois premières configurations ont été figées avant cette mesure. Le catalogue reste commun. "
             "La quatrième variante a été ajustée après observation des erreurs. Son score est descriptif uniquement.",
             "", *tableau,*controle, "", "## Mise au point", "", *tableau,
             *[ligne(k,t,reglage) for k,t in essais.items()],
             "", "## Ensemble des recettes","", *tableau,*bilan,"","## Variante ajustée par recette","",*tableau,
             *[ligne(k,test,v) for k,v in requetes.items()],"","## Écarts du prototype","",*erreurs,
             "", "## Classification des produits", "",
             f"{changements} mots-clés ajoutés ou modifiés. Parmi les {len(anciens_ecarts)} désaccords de rayon "
             f"de l’étape 19, {len(persistants)} persistent. Les anciens rayons ne sont pas une référence validée. "
             "Les mesures ci-dessus concernent les ingrédients, pas la localisation physique en magasin.",
             "", "## Libellés sans règle", "", *[f"- {p['ean']} · {p['libelle']}" for p in sans],
             "", "## Requêtes et références", ""]
    for titre,mots in requetes.items():
        texte.extend([f"### {titre}", "", *[f"- {m} · {', '.join(attendu[m]) or 'aucun produit attendu'}" for m in mots],""])
    (SORTIE/"rapport.md").write_text("\n".join(texte),encoding="utf-8")
    (SORTIE/"mesures.json").write_text(json.dumps(dict(recettes=requetes,attendus=attendu,
             essais=essais, noms=noms),ensure_ascii=False,indent=2),encoding="utf-8")


if __name__ == "__main__":
    mesurer()
