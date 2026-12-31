"""Étude hors ligne des ingrédients et rayons. Aucune publication."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import unicodedata

from qualite_promos import cle

DOSSIER = Path(__file__).resolve().parent / ".simulation-promos"
EP, FR, FL, TR, BP, SU = (
    "Épicerie", "Frais / Crèmerie", "Fruits & Légumes",
    "Charcuterie / Traiteur", "Boucherie / Poisson", "Surgelés")


def normaliser(t):
    return re.sub(r"[^\w]+", " ", unicodedata.normalize("NFC", cle(t))).strip()


# Les expressions longues passent avant les mots simples. Aucune recherche par
# sous-chaîne dans une saveur, un complément ou le nom d'une marque.
LEXIQUE = {
    FL: """kiwi|kaki|citron|lime|avocat|échalote|fruit de la passion|chou-fleur|oignon doux""",
    BP: """poulet|colin|truite|crevette|gambas|langoustine|lieu noir|saumon|moule|thon""",
    FR: """fromage|fromage blanc|fromage frais|emmental|brie|mozzarella|cantal|féta|comté|gouda|morbier|
        gruyère|cancoillotte|reblochon|tomme|rocamadour|camembert|chabichou|coulommiers|saint-nectaire|
        mascarpone|skyr|yaourt|beurre|margarine|lait|crème fraîche|crème fouettée|crème dessert|
        riz au lait|semoule au lait|liégeois|flan|tofu|fondue|neufchâtel|beaufort|fourme|
        langres|abondance|époisses|ossau-iraty|pont-l'évêque|parmesan""",
    SU: """glace|sorbet|bûche glacée|dessert glacé|frites|pommes noisettes|pommes rissolées|rösti""",
    TR: """jambon|jambon cru|jambon cuit|saucisson|saucisse|saumon fumé|truite fumée|terrine|pâté|
        magret|rillettes|foie gras|lardons|saindoux|mortadelle|salami|rosette|fuet|soubressade|
        blini|houmous|tzatziki|guacamole|tarama|tartinable|sandwich|préfou|quiche|pizza|boudin|
        croque-monsieur|quenelle|flammekueche|confit de canard|gésier|accras|taboulé|paella""",
    EP: """compote|biscuit|gâteau|bonbon|chocolat|chips|sauce|sauce tomate|sauce barbecue|sauce pesto|
        farine|biscotte|riz|noix|pistache|noisette|amande|cannelle|poivre|café|thé|infusion|tapenade|
        huile|vinaigre|vinaigrette|mayonnaise|moutarde|confiture|miel|marmelade|lentille|raisin sec|
        crème de marrons|crème de vinaigre|sucre|sel|curry|cumin|arôme|herbes de provence|persillade|
        épice|piment|olive|fleur de sel|cornichon|semoule|spaghetti|tagliatelle|pâte à tartiner|
        pâte à sucre|lait concentré|beurre de cacahuète|châtaigne|pruneau|datte|jus|nectar|sirop|nouille|
        céréales|muesli|bouillon|soupe|purée|couscous|flocon|pépites de chocolat|levure|gaufre|gaufrette|
        cookie|chewing-gum|confiserie|cacahuète|assaisonnement|nappage|pâte de fruits|haricot|pois chiche|
        quinoa|quinoa rouge|cake|ravioli|blé|coriandre|thym|ciboulette|mélange d'épices|mélange de baies|
        sablé|chicorée|gelée|curcuma|paprika|estragon|gingembre|romarin|fenouil|laurier|safran|badiane|
        cardamome|origan|boulgour|orge|condiment|croûton|polenta|macaroni|ketchup|tapioca|granola|caramel|
        ramen|gélatine|agar-agar|pignon|brownie|spéculoos|chapelure|anis|cerfeuil|sauge|gressin|coulis|
        vermicelle|épaississant|fumet|biscuit apéritif|tomate séchée|maïs|cassoulet|ratatouille|
        tartine|pain|barre chocolatée|barre de céréales|édulcorant|crêpe|galette|biscuit sablé""",
}

ALIASES = {
    (FL,"carotte"): ["baby carottes"],
    (FL,"salade"): ["salade mélangée"],
    (FL,"crudités"): ["plateau apero crudités"],
    (BP,"saumon"): ["pavés de saumon"],
    (BP,"truite"): ["cœur de filet de truite"],
    (BP,"foie de volaille"): ["foies de volaille"],
    (BP,"bœuf"): ["viande de boeuf"],
    (BP,"fruits de mer"): ["trio de fruits de mer"],
    (BP,"noix de saint-jacques"): ["coquilles st-jacques"],
    (SU,"pomme duchesse"): ["pommes duchesse"],
    (SU,"pomme de terre préparée"): ["nids de pomme de terre","pommes de terre etoiles"],
    (SU,"poisson pané"): ["lieu pané","nuggets de poisson"],
    (SU,"feuilleté"): ["mini feuilletés","bouchées feuilletés"],
    (TR,"charcuterie"): ["assiette de charcuterie","assortiment de charcuterie"],
    (TR,"pâté en croûte"): ["mini pâté en croûte"],
    (TR,"saucisson"): ["mini saucissons"],
    (TR,"chorizo"): ["mini chorizo"],
    (TR,"pizza"): ["mini pizzas"],
    (TR,"quiche"): ["petites quiches"],
    (TR,"tarte flambée"): ["tartes flambées"],
    (TR,"poulet rôti"): ["emincés de poulet rôti"],
    (TR,"ktipiti"): ["ktipiti"],
    (FR,"crème liquide"): ["crème fluide"],
    (FR,"pâte feuilletée"): ["pâte feuilletée"],
    (FR,"pont-l'évêque"): ["pont l evêque"],
    (FR,"maroilles"): ["quart maroilles"],
    (FR,"époisses"): ["epoisses"],
    (FR,"bleu d'auvergne"): ["bleu d'auvergne"],
    (FR,"dessert pâtissier"): ["dessert pâtissier","dessert croustillant","dessert cheesecake",
                            "dessert tartelettes","desserts tarte","dessert tiramisu"],
    (FR,"fromage blanc"): ["dessert fromage blanc"],
    (EP,"vanille"): ["gousse de vanille","extrait vanille"],
    (EP,"concentré de tomate"): ["double concentré de tomate","double concentré de tomates"],
    (EP,"pulpe de tomate"): ["pulpe de tomate","tomates pulpe"],
    (EP,"oignon semoule"): ["oignon semoule"],
    (EP,"champignon"): ["champignons émincés"],
    (EP,"petit pois"): ["petits pois"],
    (EP,"poivron grillé"): ["poivrons grillés"],
    (EP,"légumes pour couscous"): ["légumes pour couscous"],
    (EP,"baie rose"): ["baies roses"],
    (EP,"fruit confit"): ["fruits confits","bigarreaux confits","bigarreaux rouges confits"],
    (EP,"levure chimique"): ["poudre à lever"],
    (EP,"barre protéinée"): ["barre protéinée"],
    (EP,"bonbon"): ["bêtises de cambrai","bêtises de cambral"],
    (EP,"biscuit"): ["assortiment de biscuits"],
    (EP,"sauce"): ["assortiment de sauces"],
    (EP,"vinaigre"): ["vinaigne balsamique"],
    (EP,"toast"): ["toasts fins"],
    (EP,"soupe de poisson"): ["bisque de homard"],
    (TR,"foie gras"): ["bloc de foie gras", "blocs de foie gras"],
    (TR,"plat préparé"): ["plat cuisiné", "plat familial", "plats cuisinés", "plat préparé", "plat individuel"],
    (TR,"blini"): ["mini blinis"],
    (TR,"mousse de canard"): ["mousse de canard"],
    (TR,"saumon fumé"): ["saumon fumé", "saumon fumé sauvage", "filet de saumon fumé","émincés de saumon fumé"],
    (TR,"pâtes fraîches"): ["pâtes fraîches", "pâtes fraiches"],
    (TR,"gratin"): ["mini gratins", "gratin"],
    (TR,"escargot"): ["escargots préparés", "escargots de bourgogne"],
    (BP,"cabillaud"): ["filet de cabillaud"],
    (BP,"limande"): ["filet de limande", "filets de limande"],
    (BP,"canard"): ["aiguillettes de canard"],
    (FL,"ail"): ["ail violet", "ail frais"],
    (FL,"persil"): ["persil frisé", "persil frais"],
    (FL,"basilic"): ["basilic frais"],
    (FL,"oignon"): ["oignon doux", "oignons doux", "oignons jaunes","oignons de roscoff"],
    (FR,"crème"): ["crème entière", "crème fleurette", "crème liquide", "crème légère", "crème épaisse"],
    (FR,"crème fraîche"): ["crème fraiche"],
    (FR,"mousse"): ["mousse liégeoise", "mousse sur lit", "desserts mousse", "mousse au chocolat","dessert mousse","mousse à la crème"],
    (FR,"dessert"): ["dessert fruitier", "dessert gâteau", "dessert lacté", "dessert végétal"],
    (SU,"pomme dauphine"): ["pommes de terre dauphine", "pommes dauphine"],
    (SU,"pomme de terre rôtie"): ["pommes de terre façon rôtissoire"],
    (SU,"framboise enrobée"): ["framboises enrobées"],
    (EP,"ail"): ["ail"],
    (EP,"ail des ours"): ["ail des ours"],
    (EP,"persil"): ["persil"],
    (EP,"basilic"): ["basilic"],
    (EP,"poivre"): ["mélange de 5 baies"],
    (EP,"mélange d'épices"): ["mélange d epices", "mélange épices", "mélange pour"],
    (EP,"céréales"): ["mélange céréales", "mélange de céréales", "céreales"],
    (EP,"pois chiche"): ["pois chiches"],
    (EP,"tomate pelée"): ["tomates pelées"],
    (EP,"tomate séchée"): ["tomates séchées"],
    (EP,"crème de coco"): ["crème de coco"],
    (EP,"pâte de curry"): ["pâte de curry"],
    (EP,"pâte d'amande"): ["pâte d'amandes"],
    (EP,"miso"): ["pâte miso"],
    (EP,"ferment lactique"): ["ferment lactiques"],
    (EP,"édulcorant"): ["edulcorant"],
    (EP,"raisin sec"): ["raisins secs","raisins blonds"],
    (EP,"fruit sec"): ["fruits secs", "fruits sec", "mélange fruits secs"],
    (EP,"fruit au sirop"): ["fruits au sirop"],
    (EP,"préparation pour dessert"): ["préparation flan", "préparation crème", "préparation gâteau",
                                    "préparation pudding", "préparation cake", "préparation mousse",
                                    "préparation fondant","préparation brownie","préparation cookies",
                                    "préparation pour crêpes","préparation crêpes","préparation muffins",
                                    "préparation cannelés","préparation pour gâteau","préparation pour crème"],
    (EP,"décor pâtissier"): ["décors pour pâtisserie"],
    (EP,"barre énergétique"): ["barre energétiques", "barre énergétique", "barre repas", "barre encas"],
    (EP,"pépite de chocolat"): ["pépites chocolat", "pépites de chocolat"],
    (EP,"thon"): ["thon au naturel", "thon à l'huile", "thon entier"],
    (EP,"cracker"): ["crackers","mini-crackers"],
    (TR,"magret"): ["magret de canard fumé"],
    (TR,"purée"): ["purée fraîche", "écrasé de pommes de terre"],
    (BP,"saint-jacques"): ["noix de saint-jacques", "noix de st-jacques", "coquilles saint-jacques"],
    (BP,"poulet"): ["filets de poulet", "filet de poulet", "aiguillettes de poulet"],
    (BP,"colin"): ["filets de colin", "filet de colin"],
    (BP,"crevette"): ["queues de crevettes"],
    (BP,"gambas"): ["queues de gambas"],
    (FL,"chou-fleur"): ["choux-fleurs"],
    (FL,"échalote"): ["echalotes"],
    (FR,"fromage"): ["dés de fromage", "fromage râpé", "fromage de chèvre"],
    (FR,"parmesan"): ["parmigiano"],
    (EP,"noix"): ["cerneaux de noix"],
    (EP,"barre de céréales"): ["barres céréales", "barre céréales", "barres de céréales","barre de céreales"],
    (EP,"barre chocolatée"): ["barres chocolatées"],
    (EP,"chocolat"): ["tablette de chocolat", "tablette chocolat", "tablettes de chocolat",
                     "truffes au chocolat","assortiment de chocolats","assortiments de chocolats",
                     "bouchées de chocolat","carrés de chocolat","escargots de chocolat","moulage chocolat",
                     "moulage en chocolat","palets de chocolat"],
    (EP,"sel"): ["gros sel"],
    (EP,"pâtes"): ["pâtes", "fusilli", "tagliatelles"],
    (EP,"beurre de cacahuète"): ["beurre de cacahuètes"],
    (EP,"sauce tomate"): ["sauce tomates", "sauce aux tomates"],
    (EP,"levure"): ["levure chimique", "levure de boulanger"],
    (SU,"pomme de terre rissolée"): ["pommes de terre rissolées"],
    (SU,"pomme noisette"): ["pommes noisette", "pommes noisettes"],
}


def construire_index():
    index = {}
    for rayon, texte in LEXIQUE.items():
        for mot in texte.split("|"):
            mot = mot.strip()
            index[normaliser(mot)] = (mot, rayon)
            if " " not in mot and not mot.endswith(("s","x")):
                index[normaliser(mot + ("x" if mot.endswith(("eau","eu")) else "s"))] = (mot, rayon)
    for (rayon, mot), formes in ALIASES.items():
        for forme in formes:
            index[normaliser(forme)] = (mot, rayon)
    return index


INDEX = construire_index()
MAX_MOTS = max(len(k.split()) for k in INDEX)


def proposer(libelle):
    texte = normaliser(libelle)
    mots = texte.split()
    for n in range(min(MAX_MOTS, len(mots)), 0, -1):
        debut = " ".join(mots[:n])
        if debut in INDEX:
            mot, rayon = INDEX[debut]
            if re.search(r"\b(surgelés?|surgelées?|mccain)\b", texte):
                rayon = SU
            return mot, rayon, debut
    return None, None, None


def historique(dossier):
    fichier = dossier / "carrefour.cache"
    index = defaultdict(set)
    if fichier.exists():
        donnees = json.loads(fichier.read_bytes().split(b"\n", 1)[1])
        for lot in donnees["resultats"]:
            for p in lot:
                rayon = p["rayon"]
                if "produits laitiers" in rayon.lower():
                    rayon = FR
                index[cle(p["libelle_brut"])].add((cle(p["mot_cle_matching"]), rayon))
    return index


def classer(p, references):
    ligne = {k:p[k] for k in ("ean", "libelle", "statut")}
    if p["statut"] == "exclu":
        return dict(ligne, decision="exclu", mot_cle_matching=None, rayon=None)
    mot, rayon, debut = proposer(p["libelle"])
    anciens = references.get(cle(p["libelle"]), set())
    comparaison = {}
    if mot and len(anciens) == 1:
        ancien, categorie = next(iter(anciens))
        comparaison = dict(accord_mot=mot == ancien, accord_rayon=rayon == categorie)
    decision = "proposé" if mot else "sans règle"
    return dict(ligne, decision=decision, mot_cle_matching=mot, rayon=rayon, prefixe=debut,
                historique=sorted(anciens), **comparaison)


def etudier(dossier=DOSSIER):
    source = json.loads((dossier/"simulation-directe/resultats.json").read_text(encoding="utf-8"))
    refs = historique(dossier)
    lignes = [classer(p, refs) for p in source["produits"]]
    if len({p["ean"] for p in lignes}) != len(lignes):
        raise ValueError("Identifiants non uniques")
    compares = [p for p in lignes if "accord_mot" in p]
    stats = dict(total=len(lignes), decisions=Counter(p["decision"] for p in lignes),
                 rayons=Counter(p["rayon"] for p in lignes if p["rayon"]),
                 mots_distincts=len({p["mot_cle_matching"] for p in lignes if p["mot_cle_matching"]}),
                 compares=len(compares), accords_mots=sum(p["accord_mot"] for p in compares),
                 accords_rayons=sum(p["accord_rayon"] for p in compares))
    sortie = dossier/"classification"
    sortie.mkdir(exist_ok=True)
    if len(lignes) != source["bilan"]["distincts"]:
        raise ValueError("Nombre de produits incohérent")
    (sortie/"resultats.json").write_text(json.dumps(dict(bilan=stats, produits=lignes),
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(stats)
    return lignes, stats


def rapport(lignes, b, recherche, dossier=DOSSIER):
    propositions = [p for p in lignes if p["mot_cle_matching"]]
    if set(recherche) != {p["ean"] for p in propositions}:
        raise ValueError("Le contrôle de recherche doit porter sur le même catalogue")
    echecs = [p for p in propositions if not recherche[p["ean"]]]
    retenus = [p for p in lignes if p["statut"] == "retenu"]
    classables = [p for p in retenus if p["mot_cle_matching"]]
    retrouves = sum(recherche[p["ean"]] for p in classables)
    sans = [p for p in lignes if p["decision"] == "sans règle"]
    divergences = [p for p in propositions if p.get("accord_rayon") is False]
    texte = [
        "# Classification locale — Auchy-les-Mines", "",
        f"Sur {len(lignes)} produits, {len(propositions)} ont une proposition d’ingrédient et de rayon, "
        f"{len(sans)} restent sans règle et {b['decisions']['exclu']} sont exclus.",
        f"Parmi les {len(retenus)} offres retenues à l’étape 18, {len(classables)} ont une proposition "
        f"et {retrouves} sont retrouvées par leur propre mot-clé.", "",
        "Les règles privilégient le début du titre le plus précis. Les propositions ne changent "
        "aucun statut de contrôle. Les rayons sont des regroupements pour les courses, "
        "inférés à partir des titres. Les produits frais, surgelés ou en conserve peuvent être difficiles à distinguer.",
        "", "## Répartition des propositions", "", "| Rayon | Produits |", "|---|---:|",
        *[f"| {k} | {v} |" for k,v in b["rayons"].most_common()],
        "", "## Comparaison historique", "",
        f"Sur {b['compares']} produits classés dont le titre donne une seule paire historique, "
        f"{b['accords_rayons']} rayons et {b['accords_mots']} mots-clés concordent. Les comparaisons "
        "portent sur les libellés, car les anciens résultats ne contiennent pas l’EAN. "
        "L’historique n’est pas une vérité terrain. Une soupe de carottes peut par exemple "
        "avoir été classée comme carotte. Les synonymes et différences de précision comptent comme des écarts.",
        "", "## Compatibilité avec la recherche", "",
        f"{len(propositions)-len(echecs)} produits sur {len(propositions)} sont retrouvés par leur mot-clé. "
        "Ce test ne mesure pas les faux positifs. Les noms composés peuvent être tronqués par la recherche.",
        "", "### Produits non retrouvés", "",
        *[f"- {p['ean']} · {p['mot_cle_matching']} · {p['libelle']}" for p in echecs],
        "", "## Sans règle locale", "",
        *[f"- {p['ean']} · {p['statut']} · {p['libelle']}" for p in sans],
        "", "## Rayons à comparer", "",
        *[f"- {p['libelle']} · proposé {p['rayon']} · historique {p['historique'][0][1]}" for p in divergences],
    ]
    (dossier/"classification/rapport.md").write_text("\n".join(texte)+"\n", encoding="utf-8")
    print(f"Retenues et retrouvées : {retrouves}")


if __name__ == "__main__":
    import subprocess
    lignes, stats = etudier()
    subprocess.run(["node", str(Path(__file__).with_name("verifier_matching.cjs"))], check=True)
    rapport(lignes, stats, json.loads((DOSSIER/"classification/recherche.json").read_text(encoding="utf-8")))
