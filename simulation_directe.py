"""Simulation sur cartes Carrefour, sans accès à la base ni à un modèle."""
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from bilan_direct import coherence, ean_valide
from extraction_directe import normaliser
from qualite_promos import alcool, cle


def enregistrer(fichier, contenu):
    with NamedTemporaryFile("w", dir=fichier.parent, encoding="utf-8", delete=False) as tmp:
        json.dump(contenu, tmp, ensure_ascii=False, indent=2)
    Path(tmp.name).replace(fichier)


def examiner(cartes, formats):
    c = cartes[0]
    code = c["id"]
    titre = c["titre"][0].strip() if len(c["titre"]) == 1 else ""
    offre = c["offres"][0].strip() if len(c["offres"]) == 1 else ""
    prix, ancien = c["prix_centimes"], c["ancien_centimes"]
    tailles = {f for x in cartes for f in x["formats"] if f.strip()}
    if formats.get(code):
        tailles.add(formats[code])
    taille = next(iter(tailles)) if len(tailles) == 1 else None
    coherent = coherence(dict(c, format=taille))
    motifs = []
    if not ean_valide(code):
        motifs.append("EAN invalide")
    if not titre:
        motifs.append("titre ambigu")
    if not taille:
        motifs.append("conditionnement absent ou ambigu")
    if not prix or prix < 0 or (ancien is not None and ancien <= prix):
        motifs.append("prix invalide")
    if len(c["montants"]) > 1 and ancien is None:
        motifs.append("prix initial illisible")
    if coherent is False:
        motifs.append("écart avec le tarif unitaire")
    if any(x[k] != c[k] for x in cartes[1:] for k in
           ("titre", "prix_centimes", "ancien_centimes", "unites", "offres")):
        motifs.append("conflit entre cartes")
    condition = bool(re.match(r"^(le \d|prenez en|[2-9]\d* achet)", cle(offre)))
    if not offre:
        motifs.append("remise absente ou ambiguë")
    elif condition and ancien is not None:
        motifs.append("cumul de remises à confirmer")
    elif not condition and not re.match(r"^(promo\s*:|1 acheté =)", cle(offre)):
        motifs.append("remise non reconnue")
    elif not condition and not ancien:
        motifs.append("prix initial absent")
    exclusion = None
    if alcool(titre) or re.match(r"^(champagne|gin|pastis|porto|cognac|tequila|rosé|brandy)\b", cle(titre)):
        exclusion = "alcool"
    elif re.match(r"^(bougies?|serviettes? en papier|gobelets?|caissettes?|ballons?|cure-dents?|"
                  r"moules? à gâteaux?|poche à douille|papier cuisson|sacs? de congélation)\b", cle(titre)):
        exclusion = "non alimentaire"
    elif re.search(r"cagnott|fidélité|différé", cle(offre)):
        exclusion = "remise différée"
    elif re.match(r"^décors? pour pâtisserie (anniversaire|licornes|pat' patrouille|assortiment)", cle(titre)):
        motifs.append("caractère alimentaire à confirmer")
    return dict(ean=code, libelle=titre, url="https://www.carrefour.fr"+c["chemin"],
                conditionnement=taille, prix_affiche_centimes=prix, prix_initial_centimes=ancien,
                tarif_unitaire=c["unites"], remise=offre, conditionnelle=condition,
                coherence_unitaire=coherent, pages=[x["page"] for x in cartes],
                statut="exclu" if exclusion else "à vérifier" if motifs else "retenu",
                exclusion=exclusion, alertes=motifs)


def simuler(dossier, reprise=False, collecter=False, tolerance=3):
    sortie = dossier / "simulation-directe"
    sortie.mkdir(parents=True, exist_ok=True)
    sauvegarde = sortie / "progression.json"
    if collecter:
        from extraction_directe import extraire, completer
        enregistrer(sortie / "direct.json", extraire())
        completer(sortie)
    if reprise and not sauvegarde.is_file():
        raise ValueError("Aucune simulation directe à reprendre")
    etat = json.loads(sauvegarde.read_text(encoding="utf-8")) if reprise else {}
    source = "nouvelle" if collecter else etat.get("source", "locale")
    base = sortie if source == "nouvelle" else dossier
    print("Simulation directe —", base, "— sans Gemini ni Supabase")
    brut = (base / "direct.json").read_bytes()
    complement = (base / "formats-direct.json").read_bytes()
    signature = hashlib.sha256(brut + complement)
    for module in (__file__, "extraction_directe.py", "qualite_promos.py", "bilan_direct.py", "sync_promos.py"):
        signature.update(Path(__file__).with_name(Path(module).name).read_bytes())
    empreinte = signature.hexdigest()
    if reprise and etat.get("empreinte") != empreinte:
        raise ValueError("Sources ou traitement modifiés. Relancer sans --resume.")
    capture, formats = json.loads(brut), json.loads(complement)
    groupes = defaultdict(list)
    pages = set()
    for carte in capture["cartes"]:
        # Rejouer le même décodage que Playwright depuis les champs DOM bruts.
        champs = {k: carte[k] for k in ("titre","chemin","montants","formats","unites","offres")}
        ligne = normaliser(champs, carte["page"])
        if any(ligne[k] != carte[k] for k in ("id","prix_centimes","ancien_centimes")):
            raise ValueError(f"Décodage différent de la capture page {carte['page']}")
        groupes[ligne["id"] or ligne["chemin"]].append(ligne)
        pages.add(ligne["page"])
    totaux = capture["totaux"]
    if (not groupes or not totaux or pages != set(range(1, capture["pages"]+1))
            or max(totaux)-min(totaux) > tolerance
            or max(abs(n-len(groupes)) for n in totaux) > tolerance):
        raise ValueError("Capture incomplète ou variation excessive")
    produits = etat.get("produits", [])
    debut = len(produits)
    if reprise:
        if debut > len(groupes) or etat.get("controle") != controle(produits):
            raise ValueError("Progression endommagée")
        print(f"Reprise de {debut} produits")
    for i, cartes in enumerate(groupes.values()):
        if i < debut:
            continue
        produits.append(examiner(cartes, formats))
        if len(produits) % 200 == 0 or len(produits) == len(groupes):
            enregistrer(sauvegarde, dict(source=source, empreinte=empreinte,
                        produits=produits, controle=controle(produits)))
    rapport(sortie, produits, capture, empreinte)


def controle(produits):
    return hashlib.sha256(json.dumps(produits, sort_keys=True).encode()).hexdigest()


def rapport(sortie, produits, capture, empreinte):
    statuts = Counter(p["statut"] for p in produits)
    exclusions = Counter(p["exclusion"] for p in produits if p["exclusion"])
    alertes = Counter(m for p in produits if p["statut"] == "à vérifier" for m in p["alertes"])
    retenus = [p for p in produits if p["statut"] == "retenu"]
    bilan = dict(pages=capture["pages"], cartes=len(capture["cartes"]), distincts=len(produits),
                 ean_valides=sum(ean_valide(p["ean"]) for p in produits),
                 prix=sum(bool(p["prix_affiche_centimes"]) for p in produits),
                 formats=sum(bool(p["conditionnement"]) for p in produits),
                 statuts=statuts, exclusions=exclusions, alertes=alertes,
                 conditionnelles=sum(p["conditionnelle"] for p in retenus),
                 sans_controle_unitaire=sum(p["coherence_unitaire"] is None for p in retenus),
                 coherence=Counter(str(p["coherence_unitaire"]) for p in produits))
    enregistrer(sortie/"resultats.json", dict(empreinte=empreinte, bilan=bilan, produits=produits))
    texte = ["# Simulation directe — Auchy-les-Mines", "",
             f"{bilan['pages']} pages, {bilan['cartes']} cartes et {len(produits)} produits distincts.",
             f"Carrefour annonçait entre {min(capture['totaux'])} et {max(capture['totaux'])} produits.",
             "", f"**{len(retenus)} retenus · {statuts['exclu']} exclus · {statuts['à vérifier']} à vérifier**",
             "", f"{bilan['ean_valides']} EAN valides, {bilan['prix']} prix et {bilan['formats']} conditionnements. "
             f"{bilan['cartes']-len(produits)} apparitions répétées regroupées.",
             "", f"Le tarif unitaire permet de corroborer le montant de {len(retenus)-bilan['sans_controle_unitaire']} "
             f"produits retenus. Pour les {bilan['sans_controle_unitaire']} autres, ce calcul est indisponible.",
             "", f"{bilan['conditionnelles']} offres retenues sont conditionnelles. Le prix affiché est celui "
             "du produit avant l’application des conditions d’achat. Les montants JSON sont en centimes.",
             "", "Les filtres portent sur les libellés. Un tarif unitaire non calculable ne bloque pas "
             "un montant directement lu. Aucun contrôle du volume Supabase ni des dates en mode local.",
             "", "## Motifs de contrôle ou d’exclusion", "",
             *[f"- {m} — {n}" for m,n in (alertes+exclusions).most_common()],
             "", "## Produits écartés ou à vérifier", ""]
    for p in produits:
        if p["statut"] != "retenu":
            texte.append(f"- [{p['libelle']}]({p['url']}) · {p['ean']} · {p['exclusion'] or ', '.join(p['alertes'])}")
    (sortie/"rapport.md").write_text("\n".join(texte)+"\n", encoding="utf-8")
    print(json.dumps(bilan, ensure_ascii=False))
