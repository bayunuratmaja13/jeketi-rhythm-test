// Cloudflare Pages Function -> GET /api/time
export function onRequest() {
  return new Response(JSON.stringify({ t: Date.now() }), {
    headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'access-control-allow-origin': '*' },
  });
}
