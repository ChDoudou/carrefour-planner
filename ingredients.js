// Les correspondances de produits en promotion ne garantissent pas la composition.
const Ingredients = (() => {
  const noms = {
    poulet:"Poulet", porc:"Porc", boeuf:"Bœuf", veau:"Veau", dinde:"Dinde", canard:"Canard",
    agneau:"Agneau", lapin:"Lapin", viande:"Autre viande", poisson:"Poisson", mer:"Fruits de mer",
    pates:"Pâtes", riz:"Riz", pommeDeTerre:"Pommes de terre", semoule:"Semoule", quinoa:"Quinoa",
    ble:"Blé", legume:"Légumes", fruit:"Fruits", vegetal:"Autre ingrédient végétal",
    lait:"Produits laitiers", oeuf:"Œufs", divers:"Autre compatible végétarien",
    animal:"Dérivé de viande ou de poisson"
  };
  const feculents = new Set(["pates","riz","pommeDeTerre","semoule","quinoa","ble"]);
  const animaux = new Set(["poulet","porc","boeuf","veau","dinde","canard","agneau","lapin","viande","poisson","mer","animal"]);
  const cle = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"")
    .replace(/œ/g,"oe").replace(/['’\-]/g," ").replace(/\s+/g," ").trim();
  const regles = {
    animal: /(?:cube de )?(?:bouillon|fond|fumet) (?:de |d |au )?(?:poulet|volaille|boeuf|veau|poisson)|gelatine de porc|saindoux/,
    poulet: /poulets?|poulets? rotis?/,
    porc: /porc|jambons?(?: blanc| cru| de paris| cuit)?|lardons?(?: fumes?| natures?)?|bacon|chorizo|pancetta|saucisson|poitrine fumee/,
    boeuf: /boeuf(?: hache)?|steaks? haches?(?: de boeuf)?|bavette de boeuf/,
    veau:/veau/, dinde:/dindes?/, canard:/canards?/, agneau:/agneau|mouton/, lapin:/lapins?/,
    viande:/viande hachee|volaille|merguez|saucisses?|chair a saucisse/,
    poisson: /(?:filets? de |paves? de |darnes? de )?(?:poissons?|saumons?|thon|cabillaud|morue|sardines?|maquereaux?|colin|truites?|lieu noir|merlu|anchois|soles?|dorades?|haddock|surimi)(?: fumes?| au naturel| en boite| frais)?/,
    mer: /crevettes?|moules?|calamars?|crabes?|fruits? de mer|coquilles? saint jacques|gambas?|huitres?/,
    pates: /(?:pates|spaghettis?|tagliatelles?|pennes?|macaronis?|coquillettes?|fusillis?|nouilles?|linguines?|farfalles?|feuilles? de lasagnes?)(?: fraiches| completes)?/,
    riz:/riz(?: basmati| complet| thai| a risotto| rond| blanc| long)?/,
    pommeDeTerre: /(?:puree de )?(?:pommes? de terre|patates?)|frites?|gnocchis?/,
    semoule:/semoule(?: de ble)?|graines? de couscous/, quinoa:/quinoa/, ble:/ble|boulgour/,
    legume: /(?:tomate|carotte|courgette|aubergine|oignon|echalote|poivron|brocoli|poireau|champignon|concombre|salade|epinard|radis|haricot vert|chou|lentille|legume)s?|haricots verts|petits? pois|pois chiches?|ail|gousses? d ail|mais|coulis de tomates?|tomates? cerises?/,
    fruit: /(?:pomme|poire|orange|citron|fraise|banane|avocat|framboise)s?/,
    vegetal: /lait de (?:coco|soja|riz|avoine|amande)|creme de coco|steaks? (?:vegetal|vegetaux|de soja)|tofu|huile(?: d olive| de tournesol)?|farine(?: de ble)?|sucre|basilic|persil|coriandre|thym|curry|paprika|cumin|poivre|herbes de provence|pates? (?:feuilletees?|brisees?) vegetales?/,
    lait:/lait(?: entier| demi ecreme| ecreme)?|beurre(?: doux| demi sel)?|creme(?: fraiche| liquide)?|yaourts? nature/,
    oeuf:/oeufs?|(?:blancs?|jaunes?) d oeufs?/,
    divers:/eau|sel|sel et poivre/
  };
  const exactes = Object.entries(regles).map(([k,re]) => [k,new RegExp("^(?:"+re.source+")$")]);
  function reconnaitre(nom) {
    const texte = cle(nom);
    const coupe = /^(?:blancs?|cuisses?|filets?|aiguillettes?|escalopes?|jambon|magrets?|cotes?|hauts? de cuisses?) (?:de |d )(poulet|dinde|veau|porc|boeuf|canard|agneau|lapin)$/.exec(texte);
    if (coupe) return coupe[1];
    return exactes.find(([,re]) => re.test(texte))?.[0] || "";
  }
  function analyser(r, corrections, confirmations) {
    const lignes = r.ings.map(i => {
      const id = cle(i.nom);
      const choix = corrections.get(id);
      const auto = reconnaitre(i.nom);
      return {id,nom:i.nom,auto,type:Object.hasOwn(noms,choix) ? choix : auto};
    });
    const types = [...new Set(lignes.map(l => l.type).filter(Boolean))];
    const groupes = types.filter(k => feculents.has(k) || (animaux.has(k) && k !== "animal"));
    const signature = JSON.stringify([r.nom,lignes.map(l => [l.id,l.type])]);
    const confirme = lignes.length > 0 && confirmations.get(String(r.id)) === signature;
    const titreSuspect = /\b(poulet|boeuf|porc|jambon|poisson|thon|saumon|viande|veau|agneau|crevettes?|lardons?|dinde|canard|lapin|bacon|saucisses?|chorizo|anchois|steak|poulets|cabillaud|merguez)\b/.test(cle(r.nom).replace(/\bsteaks? (vegetal|vegetaux|de soja)\b/g,""));
    const sansAnimal = !types.some(k => animaux.has(k));
    const incomplet = !lignes.length || lignes.some(l => !l.type);
    const doute = incomplet || (!confirme && sansAnimal && titreSuspect);
    return {lignes,types,groupes,signature,vegetal:sansAnimal && !doute,
      statut:doute ? "À vérifier" : confirme ? "Confirmé" : "Automatique"};
  }
  return {noms, feculents, reconnaitre, analyser};
})();
if (typeof module !== "undefined") module.exports = Ingredients;
