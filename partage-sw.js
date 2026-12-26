// Seul le partage Android est intercepté. Les pages et données restent en ligne.
const base = self.registration.scope;
const cible = new URL("recevoir-liste", base).href;
self.addEventListener("fetch", event => {
  const r = event.request;
  if (r.method === "POST" && r.url === cible) event.respondWith(recevoir(r));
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
