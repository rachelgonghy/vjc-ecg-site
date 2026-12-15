// ECG@VJC chatbot backend (Cloudflare Pages, advanced mode).
// POST /api/chat  {system, messages}  ->  {text, model, via, route}
// GET  /api/chat?popular=1            ->  {ok, build, mode, models, popular}
// Anything else is served from the files uploaded with this one (index.html).
// Needs one binding: Workers AI, variable name AI (Settings > Bindings).

const BUILD = 'v19-github-deploy';

// Tried in order. If one fails (busy, too long, daily allowance used up), the next is tried.
const MODELS = [
  '@cf/meta/llama-3.3-70b-instruct-fp8-fast',   // best answers, uses the free allowance fastest
  '@cf/meta/llama-4-scout-17b-16e-instruct',
  '@cf/meta/llama-3.1-8b-instruct-fast',        // smallest and cheapest
];

const MAX_SYSTEM_CHARS = 100000;   // the page sends at most about 90,000 characters of site content
const MAX_TURNS = 12;              // earlier turns are dropped
const MAX_ANSWER_TOKENS = 700;
const BIG_MODEL_MAX_CHARS = 80000; // Llama 3.3 70B fails on longer prompts, so those go straight to the next model

const CORS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'content-type',
  'Access-Control-Max-Age': '86400',
  'Access-Control-Expose-Headers': 'x-model',
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...CORS },
  });
}

function cleanMessages(list) {
  if (!Array.isArray(list)) return [];
  return list
    .map(m => ({
      role: m && m.role === 'assistant' ? 'assistant' : 'user',
      content: String((m && (m.content ?? m.text)) || '').slice(0, 4000),
    }))
    .filter(m => m.content.trim())
    .slice(-MAX_TURNS);
}

function answerText(out) {
  if (!out) return '';
  if (typeof out === 'string') return out;
  if (typeof out.response === 'string') return out.response;
  const c = out.choices && out.choices[0];
  if (c && c.message && typeof c.message.content === 'string') return c.message.content;
  return '';
}

async function chat(request, env) {
  if (!env.AI) return json({ error: 'Workers AI is not connected', detail: 'Add a Workers AI binding named AI in Settings > Bindings, then deploy again.' }, 500);
  let body;
  try { body = await request.json(); } catch (e) { return json({ error: 'Bad request', detail: 'Body must be JSON.' }, 400); }
  const system = String(body.system || '').slice(0, MAX_SYSTEM_CHARS);
  const messages = cleanMessages(body.messages);
  if (!messages.length || messages[messages.length - 1].role !== 'user') return json({ error: 'Bad request', detail: 'No question found.' }, 400);
  const all = system ? [{ role: 'system', content: system }, ...messages] : messages;

  const size = all.reduce((n, m) => n + m.content.length, 0);
  const models = size > BIG_MODEL_MAX_CHARS ? MODELS.slice(1) : MODELS;
  const errors = [];
  for (const model of models) {
    if (body.stream) {
      // Send the answer word by word as it is written (the page shows it as it arrives).
      try {
        const stream = await env.AI.run(model, { messages: all, max_tokens: MAX_ANSWER_TOKENS, temperature: 0.3, stream: true });
        if (stream && typeof stream.getReader === 'function') {
          return new Response(stream, { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-model': model, ...CORS } });
        }
      } catch (e) {
        errors.push(model.split('/').pop() + ': ' + String((e && e.message) || e).slice(0, 200));
        continue;
      }
    }
    try {
      const out = await env.AI.run(model, { messages: all, max_tokens: MAX_ANSWER_TOKENS, temperature: 0.3 });
      const text = answerText(out).trim();
      if (text) return json({ text, model, via: 'workers-ai', route: model === MODELS[0] ? 'main' : 'fallback' });
      errors.push(model.split('/').pop() + ': empty answer');
    } catch (e) {
      errors.push(model.split('/').pop() + ': ' + String((e && e.message) || e).slice(0, 200));
    }
  }
  const usedUp = errors.some(e => /4006|daily free allocation|neurons/i.test(e));
  return json({
    error: usedUp ? "The assistant has used up today's free allowance. Please try again tomorrow, or book a session with Ms Rachel." : 'The assistant is unavailable right now.',
    detail: usedUp ? '' : errors.join(' | '),
  }, usedUp ? 429 : 502);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/chat' || url.pathname === '/api/chat/') {
      if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
      if (request.method === 'GET') return json({ ok: true, build: BUILD, mode: 'workers-ai', models: MODELS, popular: [] });
      if (request.method === 'POST') return chat(request, env);
      return json({ error: 'Method not allowed' }, 405);
    }
    if (env.ASSETS) return env.ASSETS.fetch(request);
    return new Response('Not found', { status: 404 });
  },
};
