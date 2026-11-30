const ALLOWED = [
  'auth/v1/signup',
  'auth/v1/token',
  'rest/v1/rpc/submit_score',
  'rest/v1/rpc/claim_gifts',
  'rest/v1/leaderboard_public',
  'rest/v1/lb_config'
];

const PREFIX = '/api/lb/';

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (!url.pathname.startsWith(PREFIX)) {
      return env.ASSETS.fetch(request);
    }

    const path = url.pathname.slice(PREFIX.length);
    if (!ALLOWED.includes(path)) {
      return new Response('Not found', { status: 404 });
    }

    if (!env.SUPABASE_URL || !env.SUPABASE_KEY) {
      return new Response('Server not configured', { status: 500 });
    }

    const headers = new Headers(request.headers);
    headers.set('apikey', env.SUPABASE_KEY);

    const upstream = await fetch(env.SUPABASE_URL.replace(/\/+$/, '') + '/' + path + url.search, {
      method: request.method,
      headers,
      body: ['GET', 'HEAD'].includes(request.method) ? undefined : request.body
    });

    return new Response(upstream.body, {
      status: upstream.status,
      headers: upstream.headers
    });
  }
};
