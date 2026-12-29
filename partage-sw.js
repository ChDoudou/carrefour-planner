const base = self.registration.scope;
const cible = new URL("recevoir-liste", base).href;
// La vue de secours est autonome. Aucun appel Supabase ou OAuth en cache.
const secours = new URL("courses-hors-ligne.html", base).href;
const outils = new URL("outils-courses.js", base).href;
const ressources = [outils, new URL("theme.css",base).href, new URL("theme.js",base).href];
const version = "planner-secours-v3";
self.addEventListener("install", event => event.waitUntil((async () => {
  const cache = await caches.open(version);
  await cache.addAll([secours, ...ressources].map(url => new Request(url, {cache:"reload"})));
  await self.skipWaiting();
})()));
self.addEventListener("activate", event => event.waitUntil((async () => {
  for (const nom of await caches.keys()) {
    if (nom.startsWith("planner-secours-") && nom !== version) await caches.delete(nom);
  }
  await self.clients.claim();
})()));

async function ouvrirPage(r) {
  try {
    const reponse = await fetch(r, {signal:AbortSignal.timeout(6500)});
    if (reponse.status < 500) return reponse;
  } catch {}
  const cache = await caches.open(version);
  return await cache.match(secours) || Response.error();
}

self.addEventListener("fetch", event => {
  const r = event.request;
  if (r.method === "POST" && r.url === cible) event.respondWith(recevoir(r));
  if (r.method === "GET" && ressources.includes(r.url)) {
    event.respondWith(caches.open(version).then(async cache => await cache.match(r.url) || fetch(r)));
    return;
  }
  if (r.method !== "GET" || r.mode !== "navigate") return;
  const url = new URL(r.url);
  url.search = "";
  url.hash = "";
  if (url.href === base || url.href === base+"index.html") event.respondWith(ouvrirPage(r));
  if (url.href === secours) event.respondWith(caches.open(version).then(async cache =>
    await cache.match(secours) || fetch(r)));
});

async function recevoir(r) {
  const site = r.headers.get("Sec-Fetch-Site");
  if (r.mode !== "navigate" || (site && !["none","same-origin"].includes(site))) {
    return new Response("Partage refusé", {status:403});
  }
  try {
    const form = await r.formData();
    const texte = form.get("text") || form.get("title");
    if (typeof texte !== "string" || texte.length > 100000) throw Error();
    // L'identifiant aléatoire seul passe dans le fragment. Aucun texte dans l'URL.
    const cache = await caches.open("planner-partages-v1");
    const id = crypto.randomUUID();
    const date = Date.now();
    for (const cle of await cache.keys()) {
      const rep = await cache.match(cle);
      if (rep && date - Number(rep.headers.get("X-Date")) > 900000) await cache.delete(cle);
    }
    await cache.put(base + "partage-" + id, new Response(texte, {headers:{"X-Date":String(date)}}));
    return Response.redirect(base + "#partage=" + id, 303);
  } catch {
    return Response.redirect(base + "#partage=erreur", 303);
  }
}
