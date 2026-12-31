"""Relecture locale de la capture 31 et contrôle du contrat JSON, sans client distant."""
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

from sync_promos import CACHE, preparer_mardi

RACINE = Path(__file__).resolve().parent
SOURCE = CACHE / "etape31" / "20261224-184233"


def verifier(offres):
    sql = (RACINE / "remplacer_promos_semaine.sql").read_text(encoding="utf-8")
    exigences = re.search(r"unnest\(array\[(.*?)\]", sql, re.S)
    insertion = re.search(r"insert into public\.promos_semaine\s*\((.*?)\)", sql, re.S)
    if not exigences or not insertion:
        raise ValueError("Contrat SQL introuvable")
    champs = set(re.findall(r"'(\w+)'", exigences[1]))
    if len(champs) != 6 or champs != {c.strip() for c in insertion[1].split(",")}:
        raise ValueError("Champs SQL incohérents")
    if not isinstance(offres, list) or not offres:
        raise ValueError("Liste vide ou invalide")
    for n, ligne in enumerate(offres, 1):
        if not isinstance(ligne, dict) or set(ligne) != champs:
            raise ValueError(f"Champs incorrects ligne {n}")
        if any(not isinstance(v, str) or not v.strip() or "\0" in v for v in ligne.values()):
            raise ValueError(f"Texte invalide ligne {n}")
        if date.fromisoformat(ligne["date_fin"]).isoformat() != ligne["date_fin"]:
            raise ValueError(f"Date invalide ligne {n}")
    return json.dumps({"offres": offres}, ensure_ascii=False, allow_nan=False).encode("utf-8")


def bilan():
    avant = json.loads((SOURCE / "offres.json").read_bytes())
    capture = json.loads((SOURCE / "direct.json").read_bytes())
    offres = preparer_mardi(capture, date(2026, 12, 24))
    contenu = verifier(offres)
    restants = Counter(json.dumps(p, sort_keys=True) for p in avant)
    ajouts = []
    for p in offres:
        cle = json.dumps(p, sort_keys=True)
        if restants[cle]:
            restants[cle] -= 1
        else:
            ajouts.append(p)
    if any(restants.values()):
        raise ValueError("Offres antérieures perdues ou modifiées")
    resume = dict(avant=len(avant), apres=len(offres), ajouts=ajouts,
                  doublons=len(offres)-len({json.dumps(p,sort_keys=True) for p in offres}),
                  sans_prix=sum(p["prix_promo"]=="Prix non communiqué" for p in offres),
                  rayons=Counter(p["rayon"] for p in offres), octets=len(contenu))
    sortie = CACHE / "etape32"
    sortie.mkdir(exist_ok=True)
    (sortie/"offres.json").write_bytes(contenu)
    (sortie/"bilan.json").write_text(json.dumps(resume,ensure_ascii=False,indent=2),encoding="utf-8")
    print(len(avant), "offres inchangées,",len(ajouts),"ajouts,",resume["doublons"],"doublons")


if __name__ == "__main__":
    bilan()
