"""Contrôles locaux. Aucune connexion, aucun client Gemini ou Supabase."""
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

INCERTAIN = "Prix à vérifier"


def cle(texte):
    texte = unicodedata.normalize("NFKC", texte).casefold().replace("’", "'")
    return " ".join(texte.split())


def montant(texte):
    return D(texte.replace(",", "."))


def euros(prix):
    return f"{prix:.2f} €".replace(".", ",")


def prix_extrait(texte):
    """Seul le premier montant d'une paire explicite peut être le prix remisé."""
    m = re.fullmatch(r"(\d+(?:[.,]\d{1,2})?)\s*€?(?:\s+au lieu de\s+(\d+(?:[.,]\d{1,2})?)\s*€?)?",
                     cle(texte))
    if not m:
        return None
    prix = montant(m[1])
    if prix > 0 and (not m[2] or prix < montant(m[2])):
        return prix


def controler_fiche(f):
    """Ne pas deviner la partie entière manquante sans corroboration."""
    estimations = []
    ancien = f["ancien"]
    remise = re.fullmatch(r"(?:1 ACHETÉ = |PROMO : )(\d+)%(?: DE REMISE)?", f["offre"])
    if ancien and remise:
        estimations.append((montant(ancien) * (100-int(remise[1])) / 100, D("0.011")))
    unite = re.fullmatch(r"(\d+[.,]\d+) € / (KG|L)", f["unitaire"])
    taille = re.fullmatch(r"(?:(\d+)x)?(\d+(?:[.,]\d+)?)(kg|g|l|cl|ml)", cle(f["format"]).replace(" ", ""))
    if unite and taille and (unite[2] == "KG") == taille[3].endswith("g"):
        volume = montant(taille[2]) * int(taille[1] or 1) / {"kg":1,"g":1000,"l":1,"cl":100,"ml":1000}[taille[3]]
        estimations.append((montant(unite[1]) * volume, D("0.005") * (1 + volume)))
    fragment = f["affiche"]
    if fragment.startswith(",") and not estimations:
        return None
    candidats = ([montant(str(n) + fragment) for n in range(10)] if fragment.startswith(",")
                  else [montant(fragment)])
    valides = [p for p in candidats if p > 0 and (not ancien or p < montant(ancien))
               and all(abs(p-ref) <= marge for ref, marge in estimations)]
    return valides[0] if len(valides) == 1 else None


def fiches(sources):
    for lot, source in enumerate(sources, 1):
        page = 0
        lignes = source.splitlines()
        for i, ligne in enumerate(lignes):
            numero = re.fullmatch(r"--- PAGE (\d+) ---", ligne)
            if numero:
                page = int(numero[1])
            if i < 1 or not re.fullmatch(r"\d*,\d{2}", ligne) or lignes[i-1] == "au lieu de":
                continue
            j = i-1
            if ligne.startswith(",") and lignes[j].isdigit():
                ligne = lignes[j] + ligne
                j -= 1
            while j >= 0 and re.fullmatch(r"\(\d+\)|Frais .+|Surgelé", lignes[j]):
                j -= 1
            if j >= 2 and lignes[j-1] == "Origine":
                j -= 2
            suite = lignes[i+1:i+13]
            if suite and suite[0] == "€":
                suite = suite[1:]
            ancien = ""
            if len(suite) >= 2 and suite[0] == "au lieu de":
                ancien, suite = suite[1], suite[2:]
            if j < 0 or not suite or "€ /" not in suite[0] or (ancien and not re.fullmatch(r"\d+,\d\d", ancien)):
                continue
            pos = next((k for k,t in enumerate(suite) if t == "Ouvrir description de la promotion"
                        or re.fullmatch(r"\d*,\d\d", t)), None)
            offre = taille = ""
            if pos and pos+1 < len(suite) and suite[pos].startswith("Ouvrir"):
                offre = suite[pos+1]
                if suite[pos-1] not in ("Acheter", "Choisir mon lot", "Remplacer"):
                    taille = suite[pos-1]
            yield dict(lot=lot, page=page, nom=lignes[j], affiche=ligne, ancien=ancien,
                       unitaire=suite[0], format=taille, offre=offre)


def choisir(candidats, p, lot):
    """Ne pas associer deux formats simplement parce que leur nom coïncide."""
    possibles = [f for f in candidats if lot is None or lot in f["lots"]]
    if len(possibles) > 1:
        for critere in (
            lambda f: cle(f["offre"]) == cle(p["type_remise"]),
            lambda f: cle(f["unitaire"]) == cle(p["prix_promo"]),
            lambda f: prix_extrait(p["prix_promo"]) is not None
                      and controler_fiche(f) == prix_extrait(p["prix_promo"]),
        ):
            matches = [f for f in possibles if critere(f)]
            if matches:
                possibles = matches
            if len(possibles) == 1:
                break
    return possibles[0] if len(possibles) == 1 else None


def alcool(nom):
    return bool(re.match(r"^(liqueur|bière|cidre|vin|calvados|eau-de-vie|whisky|rhum|vodka)\b",
                         cle(nom))) and "sans alcool" not in cle(nom)


def analyser(promos, sources=None, tailles=None):
    index = defaultdict(dict)
    par_lot = defaultdict(set)
    for f in fiches(sources or []):
        nom = cle(f["nom"])
        par_lot[f["lot"]].add(nom)
        identite = tuple(f[k] for k in ("format", "unitaire", "affiche", "ancien", "offre"))
        reference = index[nom].setdefault(identite, f)
        reference.setdefault("lots", []).append(f["lot"])
    groupes = defaultdict(list)
    numeros = [i for i,n in enumerate(tailles or [],1) for _ in range(n)]
    if tailles is not None and len(numeros) != len(promos):
        raise ValueError("Nombre de promotions incompatible avec les lots")
    for i,p in enumerate(promos):
        nom = cle(p["libelle_brut"])
        if nom not in index:
            # La marque en tête peut être répétée en fin de titre par Gemini.
            mots = nom.split()
            for n in range(1, min(5, len(mots)//2 + 1)):
                suffixe = " ".join(mots[n:])
                if mots[:n] == mots[-n:] and suffixe in index:
                    nom = suffixe
                    break
        groupes[nom].append((p, numeros[i] if numeros else None))
    lignes, controles, variantes = [], [], []
    deja_vus = {}
    raisons = Counter()
    for nom, groupe in groupes.items():
        candidats = list(index.get(nom, {}).values())
        if len(candidats) > 1:
            variantes.append(candidats)
        # Une fiche ambiguë ne permet pas de choisir arbitrairement un format ou un tarif.
        separes = defaultdict(list)
        for p,lot in groupe:
            fiche = choisir(candidats, p, lot)
            signature = (p["date_fin"], candidats.index(fiche) if fiche else None)
            if not fiche:
                signature += (cle(p["type_remise"]), prix_extrait(p["prix_promo"]) or cle(p["prix_promo"]))
            separes[signature].append(p)
        for signature, copies in separes.items():
            p = copies[0].copy()
            brut = sorted({x["prix_promo"] for x in copies})
            prix = None
            if signature[1] is not None:
                f = candidats[signature[1]]
                p["libelle_brut"] = f["nom"]
                if len(candidats) > 1 and f["format"]:
                    p["libelle_brut"] += " — " + f["format"]
                prix = controler_fiche(f)
                raison = "incomplet ou incohérent" if prix is None else (
                    "corroboré par calcul" if f["affiche"].startswith(",") else "lu sur la fiche")
                if f["offre"]:
                    p["type_remise"] = f["offre"]
                if prix is not None and not f["ancien"]:
                    p["prix_promo"] = euros(prix) + " hors remise conditionnelle"
                else:
                    p["prix_promo"] = euros(prix) if prix is not None else INCERTAIN
            elif sources is None:
                prix = prix_extrait(p["prix_promo"])
                raison = "montant PDF non vérifié" if prix else "PDF ambigu"
                p["prix_promo"] = euros(prix) + " (non vérifié)" if prix else INCERTAIN
            else:
                raison = "fiche ambiguë ou hors lot" if candidats else "libellé non retrouvé"
                p["prix_promo"] = INCERTAIN
            identifiant = tuple(sorted(p.items()))
            if identifiant in deja_vus:
                precedent = deja_vus[identifiant]
                precedent["occurrences"] += len(copies)
                precedent["prix_bruts"] = sorted(set(precedent["prix_bruts"] + brut))
                continue
            raisons[raison] += 1
            controles.append(dict(nom=p["libelle_brut"], prix_bruts=brut, retenu=p["prix_promo"],
                                  motif=raison, occurrences=len(copies), fiches=candidats))
            lignes.append(p)
            deja_vus[identifiant] = controles[-1]
    absents = [next(iter(v.values())) for k,v in index.items() if k not in groupes]
    for f in absents:
        f["diagnostic"] = ("alcool probable" if alcool(f["nom"]) else
                           "offre non identifiée" if not f["offre"] else "à examiner")
    bilan = dict(extraites=len(promos), retenues=len(lignes), doublons=len(promos)-len(lignes),
                 prix_a_verifier=sum(p["prix_promo"] == INCERTAIN for p in lignes),
                 motifs=dict(raisons), libelles_source=len(index), sans_correspondance=len(absents),
                 variantes_possibles=len(variantes), omissions=dict(Counter(f["diagnostic"] for f in absents)),
                 par_lot={i: [len(n), len(n-groupes.keys())] for i,n in par_lot.items()})
    return lignes, dict(bilan=bilan, controles=controles, omissions_possibles=absents, variantes=variantes)


def ecrire_rapport(dossier, rapport):
    b = rapport["bilan"]
    texte = [
        "# Qualité des promotions d’Auchy-les-Mines", "",
        f"Sur {b['extraites']} offres extraites, {b['retenues']} sont conservées et "
        f"{b['doublons']} répétitions regroupées. **{b['prix_a_verifier']} prix restent à vérifier.**",
        f"{b['variantes_possibles']} titres correspondent à plusieurs formats ou tarifs possibles.",
        "", "## Contrôle des prix", "",
        *[f"- {motif.capitalize()} — {n}" for motif,n in b["motifs"].items()],
        "", "Un prix corroboré concorde avec les centimes affichés et le calcul de la remise "
        "ou du tarif par unité de mesure. Les offres conditionnelles indiquent le prix avant remise. "
        "Une valeur ambiguë reste marquée « Prix à vérifier ».", "",
        "## Correspondances par lot", "",
        "| Lot | Libellés source distincts | Absents de toute l’extraction |",
        "|---:|---:|---:|",
        *[f"| {i} | {n} | {a} |" for i,(n,a) in b["par_lot"].items()],
        "", f"{b['sans_correspondance']} libellés sans correspondance sur {b['libelles_source']}. "
        "Le rapprochement porte sur les titres. Plusieurs formats peuvent partager un titre. "
        "Une absence peut aussi résulter d’une exclusion ou d’une reformulation.", "",
        *[f"- {motif.capitalize()} — {n}" for motif,n in b["omissions"].items()],
        "", "## Prix à vérifier", "",
    ]
    for x in rapport["controles"]:
        if x["retenu"] == INCERTAIN:
            texte.append(f"- {x['nom']} — {x['motif']} (valeurs extraites : {', '.join(x['prix_bruts'])})")
    texte += ["", "## Libellés sans correspondance", ""]
    for f in rapport["omissions_possibles"]:
        texte.append(f"- Lot {f['lot']}, page {f['page']} — {f['nom']} ({f['diagnostic']})")
    texte += ["", "## Formats ou tarifs multiples", ""]
    for groupe in rapport["variantes"]:
        details = " / ".join(f"{f['format'] or 'format inconnu'} · {f['unitaire']} · {f['offre']}" for f in groupe)
        texte.append(f"- {groupe[0]['nom']} — {details}")
    dossier.mkdir(exist_ok=True, parents=True)
    (dossier / "qualite.md").write_text("\n".join(texte)+"\n", encoding="utf-8")
    (dossier / "qualite.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=2), encoding="utf-8")


def rapport_local():
    dossier = Path(__file__).resolve().parent / ".simulation-promos"
    signature, contenu = (dossier / "carrefour.cache").read_bytes().split(b"\n", 1)
    if hashlib.sha256(contenu).hexdigest().encode() != signature:
        raise ValueError("Sauvegarde endommagée")
    etat = json.loads(contenu)
    if etat["en_collecte"] or not etat["sources"] or len(etat["sources"]) != len(etat["resultats"]):
        raise ValueError("Simulation incomplète")
    promos = [p for lot in etat["resultats"] for p in lot]
    _, rapport = analyser(promos, etat["sources"], list(map(len, etat["resultats"])))
    rapport["creation_source"] = etat["creation"]
    rapport["empreinte_source"] = signature.decode()
    ecrire_rapport(dossier, rapport)
    print(rapport["bilan"])


if __name__ == "__main__":
    rapport_local()
