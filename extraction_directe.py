"""Prototype de lecture du Drive. Aucun client Gemini ou Supabase n'est créé."""
import json
import re
import argparse
from urllib.parse import urlsplit
from pathlib import Path
from playwright.sync_api import sync_playwright

DOSSIER = Path(__file__).resolve().parent / ".simulation-promos"
LECTURE = r"""articles => articles.map(article => {
    const valeurs = selecteur => [...new Set([...article.querySelectorAll(selecteur)]
        .map(n => n.textContent.trim()).filter(Boolean))];
    const lien = article.querySelector('a[href*="/p/"]');
    return {
        chemin: lien.pathname,
        titre: valeurs('.product-card-title__text'),
        montants: valeurs('.product-price__amount'),
        formats: valeurs('.c-tag'),
        unites: valeurs('[class*="__per-unit-label"]'),
        offres: valeurs('.sticker-promo__text')
    };
})"""


def centimes(texte):
    m = re.fullmatch(r"(\d+)(?:[.,](\d{1,2}))?€", re.sub(r"\s+", "", texte))
    if m:
        return int(m[1])*100 + int((m[2] or "").ljust(2, "0"))


def normaliser(carte, page):
    chemin = carte["chemin"].rstrip("/")
    identifiant = re.search(r"-(\d+)$", chemin)
    prix, ancien = None, None
    morceaux = re.split(r"au\s+lieu\s+de", " ".join(carte["montants"]), flags=re.I)
    if len(morceaux) <= 2:
        prix = centimes(morceaux[0])
        if len(morceaux) == 2:
            ancien = centimes(morceaux[1])
    return dict(page=page, id=identifiant[1] if identifiant else None,
                prix_centimes=prix, ancien_centimes=ancien, **carte)


def lire(page, numero):
    from sync_promos import URL_PROMOS_FILTREE, confirmer_drive
    url = URL_PROMOS_FILTREE + (f"&page={numero}" if numero > 1 else "")
    reponse = page.goto(url, wait_until="domcontentloaded", timeout=25000)
    if not reponse or not reponse.ok:
        raise RuntimeError(f"Réponse invalide page {numero}")
    page.wait_for_timeout(1700)
    confirmer_drive(page)
    cartes = page.locator('article:has(a[href*="/p/"])').evaluate_all(LECTURE)
    liens = page.locator('a[href*="/p/"]').evaluate_all("aa => aa.map(a => a.pathname)")
    if set(liens) != {c["chemin"] for c in cartes}:
        raise RuntimeError(f"Liens hors cartes page {numero}")
    return page.inner_text("body"), cartes


def ouvrir_drive(navigateur):
    from sync_promos import URL_MAGASIN_AUCHY, fermer_cookies, confirmer_drive
    page = navigateur.new_page(locale="fr-FR", viewport={"width":1920, "height":1080},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
    page.goto(URL_MAGASIN_AUCHY, wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    fermer_cookies(page)
    page.get_by_text("Choisir le Drive", exact=True).first.click(timeout=10000)
    confirmer_drive(page)
    return page


def extraire():
    from sync_promos import Collecte, MAX_PAGES
    collecte = Collecte()
    lignes = []
    with sync_playwright() as pw:
        navigateur = pw.chromium.launch(headless=True)
        page = ouvrir_drive(navigateur)
        for numero in range(1, MAX_PAGES+2):
            texte, cartes = lire(page, numero)
            if not cartes:
                texte, cartes = lire(page, numero)
            if collecte.ajouter(texte, [c["chemin"] for c in cartes]):
                break
            lignes.extend(normaliser(c, numero) for c in cartes)
            if numero == 1 or numero % 10 == 0:
                print(numero, len(collecte.produits), collecte.annonce)
        if not collecte.fin:
            raise RuntimeError("Fin non confirmée")
    return dict(pages=collecte.pages, totaux=collecte.totaux, cartes=lignes)


def completer(dossier=DOSSIER):
    """Relire uniquement les formats absents. Préserver la capture de départ."""
    from sync_promos import confirmer_drive
    cartes = json.loads((dossier / "direct.json").read_text(encoding="utf-8"))["cartes"]
    manquants = {c["id"]: c for c in cartes if c["id"] and not c["formats"]}
    sortie = dossier / "formats-direct.json"
    formats = {}
    if not manquants:
        sortie.write_text("{}", encoding="utf-8")
        return
    with sync_playwright() as pw:
        navigateur = pw.chromium.launch(headless=True)
        page = ouvrir_drive(navigateur)
        for i, (identifiant, c) in enumerate(manquants.items(), 1):
            chemin = c["chemin"]
            if not chemin.startswith("/p/") or not chemin.endswith("-" + identifiant):
                raise ValueError("Lien produit incohérent")
            r = page.goto("https://www.carrefour.fr" + chemin, wait_until="domcontentloaded")
            if not r or r.status in (403, 429):
                raise RuntimeError("Consultation des fiches interrompue")
            page.wait_for_timeout(1200)
            if r.ok and urlsplit(page.url).path.rstrip("/").endswith("-" + identifiant):
                confirmer_drive(page)
                tailles = {t.strip() for t in page.locator(".product-title__packaging").all_text_contents() if t.strip()}
                if len(tailles) == 1:
                    formats[identifiant] = tailles.pop()
            if i % 10 == 0 or i == len(manquants):
                sortie.write_text(json.dumps(formats, ensure_ascii=False, indent=2), encoding="utf-8")
                print(i, "fiches consultées,", len(formats), "formats trouvés")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--formats", action="store_true")
    if parser.parse_args().formats:
        completer()
        raise SystemExit
    donnees = extraire()
    DOSSIER.mkdir(exist_ok=True)
    (DOSSIER / "direct.json").write_text(json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8")
    print(donnees["pages"], len(donnees["cartes"]))
