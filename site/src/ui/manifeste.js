/** Images fixes préparées par `npm run images`, ou null. */
export async function chargerManifeste(base) {
  try {
    const reponse = await fetch(`${base}visite/manifeste.json`, { cache: 'no-cache' });
    return reponse.ok ? await reponse.json() : null;
  } catch {
    return null;
  }
}
