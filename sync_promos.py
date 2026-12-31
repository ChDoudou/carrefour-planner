import argparse
import hashlib
import json
import math
import tempfile
from email.utils import parsedate_to_datetime
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
import sys
import time
from datetime import date, timedelta
from collections import defaultdict, Counter
from pydantic import BaseModel, Field
from supabase import create_client
from playwright.sync_api import sync_playwright
from qualite_promos import analyser, ecrire_rapport

# --- CONFIGURATION ---
SUPABASE_URL = "https://jgpsmhhkjzofynbdbqib.supabase.co"

URL_MAGASIN_AUCHY = "https://www.carrefour.fr/magasin/auchy-les-mines"

# URL filtrée : Remises immédiates + 9 rayons alimentaires
URL_PROMOS_FILTREE = (
    "https://www.carrefour.fr/promotions?"
    "filters%5Bfacet_promotions%5D%5B0%5D=Remises%20imm%C3%A9diates&"
    "filters%5Bproduct.categories.name%5D%5B0%5D=Charcuterie%20et%20Traiteur&"
    "filters%5Bproduct.categories.name%5D%5B1%5D=Cr%C3%A8merie%20et%20Produits%20laitiers&"
    "filters%5Bproduct.categories.name%5D%5B2%5D=Epicerie%20sal%C3%A9e&"
    "filters%5Bproduct.categories.name%5D%5B3%5D=Epicerie%20sucr%C3%A9e&"
    "filters%5Bproduct.categories.name%5D%5B4%5D=Fruits%20et%20L%C3%A9gumes&"
    "filters%5Bproduct.categories.name%5D%5B5%5D=Produits%20r%C3%A9gionaux%20et%20locaux&"
    "filters%5Bproduct.categories.name%5D%5B6%5D=Surgel%C3%A9s&"
    "filters%5Bproduct.categories.name%5D%5B7%5D=V%C3%A9g%C3%A9tal%20et%20V%C3%A9g%C3%A9tarien&"
    "filters%5Bproduct.categories.name%5D%5B8%5D=Viandes%20et%20Poissons"
)

MAX_PAGES = 100
TOLERANCE = 3

BAISSE_MAX_PCT = 30
CACHE = Path(__file__).resolve().parent / ".simulation-promos"
VALIDITE = 6 * 3600
MAX_ESSAIS = 5

# --- SCHÉMA DE SORTIE STRUCTURÉ POUR GEMINI ---
class PromoItem(BaseModel):
    libelle_brut: str = Field(description="Nom exact du produit en promotion")
    mot_cle_matching: str = Field(description="Ingrédient générique en minuscule au singulier pour matcher une recette (ex: poulet, saumon, pomme de terre, fromage, crème)")
    prix_promo: str = Field(description="Prix final affiché (ex: 4,99€ ou 12,50€/kg)")
    type_remise: str = Field(description="Type de réduction immédiate (ex: -30% immédiat, -20%, 2+1 offert, -1,50€)")
    rayon: str = Field(description="Rayon parmi: Fruits & Légumes, Boucherie / Poisson, Frais / Crèmerie, Charcuterie / Traiteur, Épicerie, Surgelés")
    date_fin: str = Field(description="Date de fin de validité de l'offre au format YYYY-MM-DD. Si non précisée, mettre le prochain lundi.")

class ListePromos(BaseModel):
    promotions: list[PromoItem]

def fermer_cookies(page):
    """Ferme la bannière cookies Carrefour."""
    for sel in ["#onetrust-accept-btn-handler", "button:has-text('Tout accepter')", "button:has-text('Continuer sans accepter')"]:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=1500):
                btn.click(force=True)
                page.wait_for_timeout(800)
                return
        except Exception:
            pass

def nettoyer_texte_page(texte_brut: str) -> str:
    """Supprime le menu de navigation et le pied de page répétitifs pour ne garder que la grille produits."""
    lignes = [l.strip() for l in texte_brut.splitlines() if l.strip()]
    lignes_filtrees = [
        l for l in lignes
        if not l.startswith(("Aller au contenu", "Mon magasin", "Mes listes", "Mon panier", "Besoin d'aide", "Mentions légales"))
    ]
    return re.sub(r"(?m)^(\d+)\n(,\d{2})$", r"\1\2", "\n".join(lignes_filtrees))

@dataclass
class Collecte:
    annonce: int = 0
    liens: int = 0
    produits: set[str] = field(default_factory=set)
    pages: int = 0
    totaux: list[int] = field(default_factory=list)
    derniers: set[str] = field(default_factory=set)
    fin: bool = False
    total_refuse: int | None = None

    def ajouter(self, texte, chemins, *, relecture=False):
        totaux = {int(re.sub(r"\s", "", n)) for n in re.findall(
            r"(?im)^[ \t]*(\d+(?:[ \u00a0\u202f]\d{3})*) promotions?[ \t]*$", texte)}
        fiches = {p.rstrip("/") for p in chemins if p.startswith("/p/") and len(p) > 3}
        if len(totaux) > 1 or 0 in totaux or (fiches and not totaux):
            raise RuntimeError("Total Carrefour absent ou ambigu")
        total = next(iter(totaux), None)
        observations = self.totaux + list(totaux)
        if observations and max(observations) - min(observations) > TOLERANCE:
            self.total_refuse = total
            raise RuntimeError(f"Amplitude excessive : {min(observations)} à {max(observations)}")
        if not fiches:
            if (relecture or not self.pages or "€" in texte or
                    not re.search(r"Aucun produit|Trouver un magasin|Rappel produits", texte, re.I)):
                raise RuntimeError("Page vide ou incomplète sans fin vérifiable")
            if max(abs(len(self.produits) - n) for n in observations) > TOLERANCE:
                raise RuntimeError(f"Fin prématurée : {len(self.produits)} fiches distinctes")
            self.totaux = observations
            self.fin = True
            return True
        if relecture:
            if fiches != self.derniers:
                raise RuntimeError("Dernière page modifiée. Relancer sans --resume.")
            self.totaux = observations
            return False
        if fiches <= self.produits:
            raise RuntimeError(f"Page sans nouveau produit ({len(self.produits)}/{total})")
        if len(self.produits | fiches) > min(observations) + TOLERANCE:
            raise RuntimeError("Trop de fiches distinctes")
        if self.totaux and total != self.totaux[-1]:
            print(f"Variation page {self.pages + 1} : {self.totaux[-1]} → {total}")
        self.annonce = self.annonce or total
        self.totaux = observations
        self.derniers = fiches
        self.produits.update(fiches)
        self.liens += len(fiches)
        self.pages += 1
        return False


def confirmer_drive(page):
    page.wait_for_function(r"""() => [...document.querySelectorAll('button, a')].some(
        el => el.getClientRects().length &&
        /^Drive\s+Auchy[\s-]+les[\s-]+Mines$/i.test(el.innerText.trim())
    )""", timeout=10000)


def recuperer_et_regrouper_pages(etat, chemin) -> list[str]:
    """Parcourt toutes les pages de promos d'Auchy-les-Mines et regroupe le texte en gros lots."""
    print("🌐 Connexion à Carrefour Auchy-les-Mines...")
    collecte = etat.collecte
    pages_textes = etat.sources
    reprise = collecte.pages

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            locale="fr-FR"
        )
        page = context.new_page()

        # 1. Sélectionner Auchy-les-Mines
        page.goto(URL_MAGASIN_AUCHY, wait_until="domcontentloaded", timeout=30000)
        page.wait_for_timeout(2500)
        fermer_cookies(page)

        try:
            page.get_by_text("Choisir le Drive", exact=True).first.click(timeout=10000)
            confirmer_drive(page)
            print("📍 Drive Auchy-les-Mines confirmé.")
        except Exception as exc:
            raise RuntimeError("Magasin non confirmé, collecte annulée") from exc

        # 2. Boucler sur toutes les pages jusqu'à la fin réelle du catalogue
        for num_page in range(max(1, reprise), MAX_PAGES + 2):
            url_page = URL_PROMOS_FILTREE if num_page == 1 else f"{URL_PROMOS_FILTREE}&page={num_page}"
            try:
                reponse = page.goto(url_page, wait_until="domcontentloaded", timeout=25000)
                if not reponse or not reponse.ok:
                    raise RuntimeError("Réponse HTTP invalide")
                page.wait_for_timeout(1500)
                if num_page == max(1, reprise):
                    fermer_cookies(page)

                confirmer_drive(page)
                chemins = page.locator('a[href*="/p/"]').evaluate_all("aa => aa.map(a => a.pathname)")
                brut = page.inner_text("body")
                if not chemins and collecte.pages and "€" not in brut:
                    # Confirmer la page vide par une seconde navigation indépendante.
                    reponse = page.reload(wait_until="domcontentloaded", timeout=25000)
                    if not reponse or not reponse.ok:
                        raise RuntimeError("Fin de catalogue non confirmée")
                    page.wait_for_timeout(2500)
                    confirmer_drive(page)
                    chemins = page.locator('a[href*="/p/"]').evaluate_all("aa => aa.map(a => a.pathname)")
                    brut = page.inner_text("body")
                if num_page > MAX_PAGES and chemins:
                    raise RuntimeError("Limite de pages atteinte")
                if collecte.ajouter(brut, chemins, relecture=num_page == reprise):
                    print(f"🏁 {len(collecte.produits)}/{collecte.annonce} fiches distinctes collectées.")
                    break
                if num_page == reprise:
                    continue
                texte = nettoyer_texte_page(brut)
                pages_textes.append(f"--- PAGE {num_page} ---\n{texte}")
                if chemin:
                    etat.verifier_age()
                    etat.enregistrer(chemin)
                if num_page % 10 == 0:
                    print(f"🛒 {num_page} pages aspirées...")
            except RuntimeError as e:
                raise RuntimeError(f"Page {num_page} : {e}") from e
            except Exception as e:
                raise RuntimeError(f"Collecte interrompue page {num_page}") from e
        else:
            raise RuntimeError("Limite de pages atteinte sans fin de catalogue confirmée")

        browser.close()

    print(f"📦 Total : {len(pages_textes)} pages aspirées. Regroupement en lots pour Gemini...")

    # Regrouper en gros blocs de ~100 000 caractères (~5 à 7 pages par appel Gemini)
    lots = []
    bloc_courant = ""
    for p_txt in pages_textes:
        if bloc_courant and len(bloc_courant) + len(p_txt) > 100000:
            lots.append(bloc_courant)
            bloc_courant = p_txt
        else:
            bloc_courant += "\n" + p_txt
    if bloc_courant:
        lots.append(bloc_courant)

    return lots

def delai_api(erreur):
    """Retry-After HTTP (secondes ou date) et RetryInfo de Google."""
    headers = getattr(getattr(erreur, "response", None), "headers", {}) or {}
    valeur = headers.get("Retry-After") or headers.get("retry-after")
    secondes = 0
    if valeur:
        try:
            secondes = int(valeur)
        except ValueError:
            try:
                secondes = parsedate_to_datetime(valeur).timestamp() - time.time()
            except (TypeError, ValueError, OverflowError):
                pass
    donnees = getattr(erreur, "response_json", None) or {}
    if isinstance(donnees, dict):
        for detail in donnees.get("error", {}).get("details", []) or []:
            if isinstance(detail, dict):
                match = re.fullmatch(r"(\d+(?:\.\d+)?)s", str(detail.get("retryDelay")))
                if match:
                    secondes = max(secondes, float(match[1]))
    return max(0, math.ceil(secondes))


def appel_gemini(operation, rapport):
    for essai in range(1, MAX_ESSAIS + 1):
        rapport.appels += 1
        try:
            return operation()
        except Exception as exc:
            code = str(getattr(exc, "code", None) or getattr(exc, "status_code", None)
                       or getattr(getattr(exc, "response", None), "status_code", None))
            if code not in ("429", "503"):
                raise RuntimeError(f"Gemini : erreur non réessayée ({type(exc).__name__}, {code})") from None
            rapport.erreurs[code] += 1
            motif = "limite de requêtes ou quota" if code == "429" else "service indisponible"
            attente = max(delai_api(exc), (15 if code == "429" else 5) * 2 ** (essai - 1))
            message = f"Gemini {code} ({motif}), essai {essai}/{MAX_ESSAIS}"
            if attente > 300:
                raise RuntimeError(f"{message}. Attendre au moins {attente} s avant de reprendre.") from None
            if essai == MAX_ESSAIS:
                raise RuntimeError(f"{message}. Tentatives épuisées, délai conseillé : {attente} s.") from None
            print(f"{message}. Nouvel essai dans {attente} s.")
            time.sleep(attente)
            rapport.attente += attente
            rapport.reprises_api += 1


def analyser_avec_gemini(ai_client, source_contenu, rapport, est_pdf: bool = False) -> list[dict]:
    """Extrait les promotions avec gestion automatique des pics de charge (503/429)."""
    from google.genai import types
    aujourd_hui = date.today().isoformat()
    prompt = f"""
    Nous sommes le {aujourd_hui}.
    Extrais EXHAUSTIVEMENT tous les produits ALIMENTAIRES en promotion présents dans ce texte issu de Carrefour Auchy-les-Mines.
    Ne résume pas et n'omets aucun produit : liste chaque article avec son prix promo et son type de remise immédiate.
    Conserve le libellé exact de chaque fiche, sans ajouter la marque en tête.
    Dans prix_promo indique uniquement le montant du produit, jamais le prix barré, le tarif au kg/L
    ou la condition de lot. Si le prix manque, écris "Prix à vérifier". Mets les conditions dans type_remise.
    Ignore uniquement le non-alimentaire et l'alcool.
    Déduis la date_fin exacte au format YYYY-MM-DD (sinon prochain lundi).
    """

    contents = ([appel_gemini(lambda: ai_client.files.upload(file=source_contenu), rapport), prompt]
                if est_pdf else [prompt, source_contenu])
    response = appel_gemini(lambda: ai_client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=contents,
        config=types.GenerateContentConfig(response_mime_type="application/json",
                                          response_schema=ListePromos, temperature=0.1)), rapport)
    if not response.candidates or response.candidates[0].finish_reason != "STOP":
        raise ValueError("Réponse Gemini interrompue")
    lot = ListePromos.model_validate_json(response.text)
    if not lot.promotions:
        raise ValueError("Lot Gemini vide")
    return [item.model_dump() for item in lot.promotions]

def valider_lignes(promos: list[dict]) -> list[dict]:
    if not promos:
        raise ValueError("Catalogue vide, remplacement annulé")
    lignes = []
    for brut in promos:
        item = PromoItem.model_validate(brut)
        ligne = {k: v.strip() for k, v in item.model_dump().items()}
        if not all(ligne.values()):
            raise ValueError("Champ de promotion vide")
        if date.fromisoformat(ligne["date_fin"]).isoformat() != ligne["date_fin"]:
            raise ValueError("Format de date invalide")
        lignes.append(ligne)
    return lignes


@dataclass
class RapportSimulation:
    collecte: Collecte | None
    lots: list[int] = field(default_factory=list)
    attendus: int = 0
    uniques: int | None = None
    actuel: int | None = None
    minimum: int | None = None
    appels: int = 0
    reprises_api: int = 0
    attente: int = 0
    erreurs: dict = field(default_factory=lambda: {"429": 0, "503": 0})
    reutilises: int = 0
    sauvegardes: int = 0

    def afficher(self, duree, succes):
        print("\n=== Rapport de simulation ===")
        c = self.collecte
        if c is None:
            print("Source : PDF (total Carrefour non disponible)")
        else:
            print(f"Drive Auchy-les-Mines | Pages validées : {c.pages}")
            print(f"Fiches distinctes : {len(c.produits)} | Total initial : {c.annonce or 'inconnu'}")
            if c.totaux:
                bas, haut = min(c.totaux), max(c.totaux)
                changements = sum(a != b for a, b in zip(c.totaux, c.totaux[1:]))
                print(f"Totaux acceptés : {bas} à {haut} | Amplitude : {haut-bas}/{TOLERANCE} | Changements : {changements}")
                print(f"Dernier total : {c.totaux[-1]} | Écart des fiches : {len(c.produits)-c.totaux[-1]:+d}")
            print(f"Fin de catalogue : {'confirmée' if c.fin else 'non confirmée'}")
            if c.total_refuse is not None:
                print(f"Total refusé : {c.total_refuse} | Tolérance : {TOLERANCE} produits")
            if not c.fin and c.pages:
                print("Pour reprendre la dernière sauvegarde valide : --dry-run --resume")
            print(f"Liens cumulés par page : {c.liens} | Répétitions : {c.liens - len(c.produits)}")
        print(f"Lots Gemini traités : {len(self.lots)}/{self.attendus} | Détail : {self.lots}")
        print(f"Lots réutilisés : {self.reutilises} | Lots sauvegardés au total : {self.sauvegardes}")
        print(f"Appels Gemini : {self.appels} | Erreurs : {self.erreurs} | Relances : {self.reprises_api} | Attente : {self.attente} s")
        if not succes and self.attendus and self.sauvegardes < self.attendus:
            print(f"Premier lot restant : {self.sauvegardes + 1}")
        print(f"Offres extraites : {sum(self.lots)}")
        if self.uniques is not None:
            print(f"Offres retenues : {self.uniques} | Doublons : {sum(self.lots) - self.uniques}")
            if c and c.annonce:
                print(f"Rapport offres retenues / fiches annoncées : {self.uniques / c.annonce:.2%}")
        if self.actuel is not None:
            ecart = self.uniques - self.actuel
            variation = f"{ecart / self.actuel:+.2%}" if self.actuel else "base vide"
            print(f"Supabase : {self.actuel} | Écart : {ecart:+d} ({variation}) | Minimum : {self.minimum}")
        print(f"Durée : {duree:.1f} s | Simulation {'validée' if succes else 'interrompue'} | Aucune écriture Supabase")


def verifier_volume(supabase, nombre, baisse_max, rapport=None):
    try:
        actuel = supabase.table("promos_semaine").select("id", count="exact", head=True).execute().count
    except Exception as exc:
        raise RuntimeError("Comptage Supabase impossible, remplacement bloqué.") from exc
    if type(actuel) is not int or actuel < 0:
        raise RuntimeError("Comptage Supabase invalide, remplacement bloqué.")
    minimum = (actuel * (100 - baisse_max) + 99) // 100
    if rapport:
        rapport.actuel, rapport.minimum = actuel, minimum
    print(f"Catalogue actuel : {actuel} | Promotions uniques : {nombre} | Minimum : {minimum}")
    if nombre < minimum:
        raise ValueError(f"Baisse supérieure à {baisse_max} %, remplacement bloqué.")


def synchroniser_supabase(supabase, promos: list[dict], *, dry_run: bool, baisse_max: int,
                          rapport=None, sources=None):
    liste_finale, qualite = analyser(valider_lignes(promos), sources, rapport.lots if rapport else None)
    if dry_run:
        ecrire_rapport(CACHE if sources is not None else CACHE / "pdf", qualite)
        bilan = qualite["bilan"]
        print(f"Prix à vérifier : {bilan['prix_a_verifier']} | Libellés sans correspondance : {bilan['sans_correspondance']}")
    if rapport:
        rapport.uniques = len(liste_finale)
    publier(supabase, liste_finale, dry_run, baisse_max, rapport)


def publier(supabase, liste_finale, dry_run, baisse_max, rapport=None):
    if not liste_finale:
        raise ValueError("Catalogue vide, remplacement annulé")
    verifier_volume(supabase, len(liste_finale), baisse_max, rapport)
    if dry_run:
        print("Simulation réussie. Aucune écriture dans Supabase.")
        return
    try:
        resultat = supabase.rpc("remplacer_promos_semaine", {"offres": liste_finale}).execute()
        if resultat.data != len(liste_finale):
            raise RuntimeError("Nombre de promotions non confirmé")
    except Exception as exc:
        raise RuntimeError(
            "Remplacement non confirmé. Vérifier la fonction SQL et le catalogue "
            "avant toute nouvelle tentative."
        ) from exc

    print(f"{len(liste_finale)} remises immédiates uniques d'Auchy-les-Mines synchronisées dans Supabase !")

def parametre(nom):
    valeur = os.environ.get(nom)
    if not valeur and sys.platform == "win32":
        # Une session Windows déjà ouverte peut ne pas avoir hérité de la variable.
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as cle:
                valeur = winreg.QueryValueEx(cle, nom)[0]
        except FileNotFoundError:
            pass
    if not valeur:
        raise RuntimeError(f"Variable manquante : {nom}")
    return valeur


class Sauvegarde(BaseModel):
    creation: float
    version: str
    pdf: str | None
    collecte: Collecte | None
    sources: list[str] = Field(default_factory=list)
    en_collecte: bool = False
    resultats: list[list[PromoItem]] = Field(default_factory=list)

    def verifier_age(self):
        if (not 0 <= time.time() - self.creation < VALIDITE
                or date.fromtimestamp(self.creation) != date.today()):
            raise RuntimeError("Sauvegarde expirée. Relancer --dry-run sans --resume.")

    def enregistrer(self, chemin):
        chemin.parent.mkdir(exist_ok=True)
        contenu = self.model_dump_json().encode()
        with tempfile.NamedTemporaryFile(dir=chemin.parent, delete=False) as fichier:
            temporaire = Path(fichier.name)
            fichier.write(hashlib.sha256(contenu).hexdigest().encode() + b"\n" + contenu)
        try:
            temporaire.replace(chemin)
        finally:
            temporaire.unlink(missing_ok=True)

    @classmethod
    def charger(cls, chemin, version, pdf):
        if not chemin.is_file():
            raise RuntimeError("Aucune sauvegarde disponible pour cette source.")
        empreinte, _, contenu = chemin.read_bytes().partition(b"\n")
        if empreinte != hashlib.sha256(contenu).hexdigest().encode():
            raise RuntimeError("Sauvegarde endommagée, reprise refusée.")
        etat = cls.model_validate_json(contenu)
        etat.verifier_age()
        if etat.version != version or etat.pdf != pdf or len(etat.resultats) > len(etat.sources):
            raise RuntimeError("Script ou source modifiés, reprise refusée.")
        if not etat.sources or (etat.en_collecte and (
                pdf or etat.resultats or not etat.collecte or etat.collecte.fin
                or etat.collecte.pages != len(etat.sources))):
            raise RuntimeError("Sauvegarde de collecte incohérente.")
        for lot in etat.resultats:
            valider_lignes([item.model_dump() for item in lot])
        return etat


def classement_repli(libelle):
    """Cartes des rayons alimentaires uniquement, après les exclusions de l'extracteur."""
    from classification_locale import EP, FL, FR, SU, TR, normaliser
    titre = normaliser(libelle)
    if not titre or re.search(
        r"\b(?:vins?|bières?|cidres?|champagnes?|whisk(?:y|ey)|vodka|rhum|liqueurs?|"
        r"apéritif alcoolisé|gin|pastis|porto|cognac|tequila|brandy|alcool|"
        r"lessives?|liquide vaisselle|savons?|shampooings?|nettoyants?|éponges?|"
        r"bougies?|serviettes?|gobelets?|décors?|moules?|ustensiles?|papier|"
        r"sacs?|croquettes?|litières?|chats?|chiens?)\b", titre):
        return None
    # Ne pas réduire un produit composé à un ingrédient générique par défaut.
    for debut, mot, rayon in (
        ("radis", "radis", FL), ("mélange gourmand les crudettes", "mélange de salades", FL),
        ("œufs de lompes", "œufs de lompe", TR), ("mini moelleux", "moelleux", EP),
        ("smoky cheese donuts", "donuts au fromage", SU), ("sésame mix", "mélange de sésame", EP),
        ("soufflés l original cacahuète", "soufflé à la cacahuète", EP),
        ("mimolette", "mimolette", FR), ("yaourth à boire", "yaourt à boire", FR),
    ):
        if titre == debut or titre.startswith(debut + " "):
            return mot, rayon
    return titre, "Alimentaire à préciser"


def preparer_mardi(capture, jour):
    """Même traitement sur une capture locale et sur les cartes du Drive."""
    from extraction_directe import normaliser
    from simulation_directe import examiner
    from moteur_local import classer

    groupes = defaultdict(list)
    pages = set()
    for brut in capture["cartes"]:
        champs = {k: brut.get(k) or [] for k in ("titre", "montants", "formats", "unites", "offres")}
        carte = normaliser(dict(champs, chemin=brut["chemin"]), brut["page"])
        groupes[carte["id"] or carte["chemin"]].append(carte)
        pages.add(carte["page"])
    totaux = capture["totaux"]
    if (not groupes or not totaux or not 1 <= capture["pages"] <= MAX_PAGES
            or pages != set(range(1, capture["pages"] + 1))
            or len(totaux) < len(pages) or max(totaux) - min(totaux) > TOLERANCE
            or any(abs(n - len(groupes)) > TOLERANCE for n in totaux)):
        raise ValueError("Capture incomplète ou variation excessive")

    # Convention du site : dernier jour du cycle mardi-lundi, pas une date lue sur la carte.
    fin = (jour + timedelta(days=(-jour.weekday()) % 7)).isoformat()
    facultatifs = {"conditionnement absent ou ambigu", "prix invalide", "prix initial illisible",
                   "écart avec le tarif unitaire", "prix initial absent", "conflit entre cartes"}
    lignes, ecarts = [], Counter()
    sans_prix = replis = 0
    for cartes in groupes.values():
        p = examiner(cartes, {})
        if p["exclusion"]:
            ecarts[p["exclusion"]] += 1
            continue
        if any(c["titre"] != cartes[0]["titre"] or c["offres"] != cartes[0]["offres"]
               for c in cartes[1:]):
            ecarts["identité ou remise contradictoire"] += 1
            continue
        motifs = [m for m in p["alertes"] if m not in facultatifs]
        if motifs:
            ecarts[motifs[0]] += 1
            continue
        produit = classer(p)
        if produit["decision"] == "sans règle":
            repli = classement_repli(p["libelle"])
            if not repli:
                ecarts["hors alimentation ou ambigu"] += 1
                continue
            produit["mot_cle_matching"], produit["rayon"] = repli
            replis += 1
        elif produit["decision"] != "proposé":
            ecarts[produit["decision"]] += 1
            continue
        montant = p["prix_affiche_centimes"]
        if not montant or set(p["alertes"]) - {"conditionnement absent ou ambigu"}:
            prix = "Prix non communiqué"
            sans_prix += 1
        else:
            prix = f"{montant // 100},{montant % 100:02d} €"
            if p["conditionnelle"]:
                prix += " avant remise"
        titre = p["libelle"]
        if p["conditionnement"]:
            titre += " — " + p["conditionnement"]
        lignes.append(dict(libelle_brut=titre, mot_cle_matching=produit["mot_cle_matching"],
                           prix_promo=prix, type_remise=p["remise"], rayon=produit["rayon"],
                           date_fin=fin))
    print(f"{len(pages)} pages, {len(groupes)} produits, {len(lignes)} offres retenues, "
          f"{replis} par repli, {sans_prix} sans prix fiable. Fin de cycle estimée : {fin}. Écartés : {dict(ecarts)}")
    return valider_lignes(lignes)


def mardi(args):
    if args.dry_run:
        capture = json.loads((CACHE / "direct.json").read_bytes())
    else:
        from extraction_directe import extraire
        capture = extraire()
    lignes = preparer_mardi(capture, date.today())
    if args.dry_run:
        print("Simulation terminée sans accès à Supabase.")
        return
    client = create_client(SUPABASE_URL, parametre("SUPABASE_SECRET_KEY"))
    publier(client, lignes, False, args.baisse_max)


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False,
        description="Drive Auchy et classement local. Sans --dry-run, remplace le catalogue Supabase.")
    parser.add_argument("--gemini", action="store_true", help="Ancien traitement optionnel, notamment pour les PDF")
    parser.add_argument("pdf", nargs="?", type=Path, help="Catalogue PDF local au lieu du site Carrefour")
    parser.add_argument("--dry-run", action="store_true",
        help="Simulation sur la capture locale par défaut, sans service distant")
    parser.add_argument("--direct", action="store_true",
        help="Avec --dry-run, diagnostic détaillé historique des cartes et formats, distinct du traitement du mardi")
    parser.add_argument("--collecter", action="store_true",
        help="Avec --dry-run --direct, actualiser la capture via Playwright avant analyse")
    parser.add_argument("--resume", action="store_true",
        help="Avec --dry-run, reprendre la dernière simulation de la même source (6 h maximum, même jour)")
    parser.add_argument("--baisse-max", type=int, default=BAISSE_MAX_PCT, metavar="POURCENT",
        help="Baisse maximale autorisée en pourcentage entier (0 à 99, défaut : %(default)s)")
    args = parser.parse_args(argv)
    if not 0 <= args.baisse_max <= 99:
        parser.error("--baisse-max doit être compris entre 0 et 99")
    if args.pdf and not args.gemini:
        parser.error("Le traitement PDF historique nécessite --gemini")
    if args.collecter and not args.direct:
        parser.error("--collecter exige --dry-run --direct")
    if args.direct:
        if not args.dry_run or args.gemini or args.baisse_max != BAISSE_MAX_PCT:
            parser.error("--direct exige --dry-run sans PDF ni seuil Supabase")
        if args.collecter and args.resume:
            parser.error("Choisir une nouvelle collecte ou la reprise locale")
        from simulation_directe import simuler
        return simuler(CACHE, args.resume, args.collecter, TOLERANCE)
    if args.resume and not args.dry_run:
        parser.error("--resume exige --dry-run pour exclure toute écriture Supabase")
    if not args.gemini:
        if args.resume and not args.direct:
            parser.error("La reprise locale exige --dry-run --direct")
        return mardi(args)
    if args.pdf and (args.pdf.suffix.lower() != ".pdf" or not args.pdf.is_file()):
        parser.error("Le fichier indiqué doit être un PDF existant")
    if args.dry_run:
        print("Simulation : Supabase en lecture seule. Gemini peut consommer du quota.")
    rapport = RapportSimulation(None if args.pdf else Collecte())
    debut = time.monotonic()
    succes = False
    try:
        executer(args, rapport)
        succes = True
    finally:
        if args.dry_run:
            rapport.afficher(time.monotonic() - debut, succes)


def executer(args, rapport):
    pdf = hashlib.sha256(args.pdf.read_bytes()).hexdigest() if args.pdf else None
    chemin = CACHE / (f"{pdf}.cache" if pdf else "carrefour.cache")
    version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    if args.resume:
        etat = Sauvegarde.charger(chemin, version, pdf)
        rapport.collecte = etat.collecte
        rapport.reutilises = rapport.sauvegardes = len(etat.resultats)
        print(f"Reprise de la collecte du {time.ctime(etat.creation)} : {rapport.reutilises} lots validés.")
    else:
        etat = Sauvegarde(creation=time.time(), version=version, pdf=pdf,
                          collecte=rapport.collecte, sources=["PDF"] if args.pdf else [],
                          en_collecte=not args.pdf)
        if args.dry_run and args.pdf:
            etat.enregistrer(chemin)
    if etat.en_collecte:
        if etat.collecte.pages:
            print(f"Reprise : contrôle de la page {etat.collecte.pages} avant de poursuivre.")
        lots = recuperer_et_regrouper_pages(etat, chemin if args.dry_run else None)
        if not etat.collecte.fin or not lots:
            raise RuntimeError("Collecte non confirmée, analyse bloquée.")
        etat.sources = lots
        etat.en_collecte = False
        if args.dry_run:
            etat.enregistrer(chemin)
    rapport.attendus = len(etat.sources)
    rapport.lots = [len(lot) for lot in etat.resultats]
    supabase = create_client(SUPABASE_URL, parametre("SUPABASE_SECRET_KEY"))
    if len(etat.resultats) < rapport.attendus:
        from google import genai
        from google.genai import types
        ai_client = genai.Client(api_key=parametre("GEMINI_API_KEY"),
            http_options=types.HttpOptions(retry_options=types.HttpRetryOptions(attempts=1)))
    for idx in range(len(etat.resultats), rapport.attendus):
        if args.dry_run:
            etat.verifier_age()
        source = str(args.pdf) if args.pdf else etat.sources[idx]
        lot = analyser_avec_gemini(ai_client, source, rapport, est_pdf=bool(args.pdf))
        valider_lignes(lot)
        etat.resultats.append([PromoItem.model_validate(item) for item in lot])
        if args.dry_run:
            etat.enregistrer(chemin)
            rapport.sauvegardes += 1
        rapport.lots.append(len(lot))
        print(f"🧠 Lot {idx+1}/{rapport.attendus} : {len(lot)} promotions extraites.")
        if idx + 1 < rapport.attendus:
            time.sleep(5)
    toutes_promos = [item.model_dump() for lot in etat.resultats for item in lot]
    synchroniser_supabase(supabase, toutes_promos, dry_run=args.dry_run,
                          baisse_max=args.baisse_max, rapport=rapport,
                          sources=None if args.pdf else etat.sources)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, OSError) as erreur:
        sys.exit(str(erreur))
