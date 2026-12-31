"""Vérification croisée locale, sans chargement du site, d'un SDK ou d'une API."""
import json
import subprocess
from collections import Counter
from pathlib import Path
from moteur_local import classer, rechercher
from classification_locale import DOSSIER
from mesurer_recettes import noter


def charger(chemin):
    return json.loads((DOSSIER/chemin).read_text(encoding="utf-8"))


def verifier():
    dossier = DOSSIER/"etape21"
    produits = charger("simulation-directe/resultats.json")["produits"]
    precedent = charger("etape20/mesures.json")
    recettes = charger("etape21/recettes.json")
    anciens = precedent["attendus"]
    nouveaux = {q:v for r in recettes.values() for q,v in r.items()}
    assert not anciens.keys() & nouveaux.keys()
    attendu = anciens | nouveaux
    noms = {p["ean"]:p["libelle"] for p in produits if p["statut"]=="retenu"}
    assert all(set(v)<=noms.keys() for v in attendu.values())
    classes = [classer(p) for p in produits]
    requetes = sorted(set(attendu) | {p["mot_cle_matching"] for p in classes if p["mot_cle_matching"]})
    js = json.loads(subprocess.check_output(["node","tester_moteur.cjs"],cwd=Path(__file__).parent,
        input=json.dumps(dict(produits=produits,requetes=requetes)).encode()))
    for p, ligne in zip(classes,js["classes"],strict=True):
        assert ligne == [p[k] for k in ("ean","mot_cle_matching","rayon","decision")], (ligne,p)
    for q in requetes:
        assert js["recherches"][q] == list(rechercher(q,classes)), q
    exacts = {q:js["recherches"][q][0] for q in attendu}
    inclus = {q:exacts[q]+js["recherches"][q][1] for q in attendu}
    temoin = precedent["essais"]["Variante après examen des erreurs"]
    def ligne(titre, test, mots):
        return "| "+" | ".join(map(str,[titre,*noter(attendu,test,mots)]))+" |"
    premier = charger("etape21/premier-essai.json")["exacts"]
    bilan = [ligne("Étape 20 sur les 24 recettes initiales",temoin,anciens),
             ligne("Étape 21 sur les 24 recettes initiales",exacts,anciens),
             ligne("8 nouvelles recettes avant ajustement",premier,nouveaux),
             ligne("8 nouvelles recettes après ajustement",exacts,nouveaux),
             ligne("Ensemble des 32 recettes",exacts,attendu)]
    print("\n".join(bilan))
    motifs = Counter(p["decision"] for p in classes)
    print(motifs,len(requetes))
    erreurs = []
    for q,refs in attendu.items():
        for type_erreur, codes in [("manqué",set(refs)-set(inclus[q])),
                                   ("substitution",set(inclus[q])-set(exacts[q])),
                                   ("faux positif",set(exacts[q])-set(refs))]:
            erreurs.extend(f"- {q} · {type_erreur} · {ean} · {noms[ean]}" for ean in sorted(codes))
    print("\n".join(erreurs))
    tableau = ["| Groupe | Corrects | Faux positifs | Manqués | Précision | Rappel | F1 |",
               "|---|---:|---:|---:|---:|---:|---:|"]
    rapport = ["# Recherche locale — contrôle hors ligne", "",
        f"{len(classes)} produits classés ou examinés, {len(noms)} offres retenues à l’étape 18. "
        f"{motifs['exclu']} exclusions conservées et {motifs['à confirmer']} classifications provisoires. "
        "Seules les offres retenues avec une classification proposée sont suggérées automatiquement.",
        "",f"Python et JavaScript donnent les mêmes classements et réponses sur {len(requetes)} requêtes. "
        "Le test JavaScript vérifie CommonJS et un contexte isolé sans module. Aucun test visuel du site.",
        "", "## Résultats stricts", "", *tableau, *bilan, "",
        f"Référence manuelle de {len(attendu)} requêtes et {sum(map(len,attendu.values()))} paires ingrédient–EAN. "
        "Les offres communes à plusieurs recettes sont comptées une fois par requête. "
        "Les alternatives sont exclues des résultats stricts. La précision est la part de suggestions pertinentes, "
        "le rappel la part des produits attendus effectivement retrouvés. F1 est leur moyenne harmonique.",
        "", "Les 24 recettes initiales ont servi aux corrections. Les huit nouvelles utilisent des termes différents "
        "sur le même catalogue. Les références sont fondées sur les libellés, sans validation externe. "
        "Un lait concentré demi-écrémé sucré omis dans la référence initiale a été ajouté pour les deux mesures. "
        "Le lait aromatisé au chocolat est écarté de cette demande. Seul le résultat avant ajustement "
        "mesure la généralisation des règles à ces huit nouvelles recettes.",
        "", "## Nouvelles recettes", "", *tableau, *[ligne(k,exacts,v) for k,v in recettes.items()],
        "", "## Écarts et alternatives", "", *erreurs,
        "", "## Classements provisoires", "",
        *[f"- {p['libelle']} · {p['rayon']} · {p['ean']}" for p in classes if p["decision"]=="à confirmer"]]
    (dossier/"rapport.md").write_text("\n".join(rapport)+"\n", encoding="utf-8")
    (dossier/"resultats.json").write_text(json.dumps(dict(produits=classes,attendus=attendu,
        exacts=exacts,alternatives={q:js["recherches"][q][1] for q in attendu}),
        indent=2,ensure_ascii=False),encoding="utf-8")


if __name__=="__main__":
    verifier()
