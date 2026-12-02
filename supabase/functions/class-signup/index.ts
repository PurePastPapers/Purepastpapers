// Makes a pupil account from a class invitation without a confirmation email, then adds it to
// the class. A whole class signing up in one lesson would otherwise hit the auth email limits.
// The join code is the gate: it must belong to a live class whose teacher has joining switched
// on, and class_signup_check caps accounts per class per day and per network per hour.
// Called signed out from js/data/api.js (signUpWithClassCode); the page then logs in as normal.

const origins = new Set([
  'https://purepastpapers.com',
  'https://www.purepastpapers.com',
  'http://localhost:5173',
  'http://127.0.0.1:5173',
]);
const MIN_PASSWORD = 8; // js/config/app.config.js LIMITS.minPasswordLength
const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,}$/;
const CODE = /^[A-F0-9]{10}$/;
const POLICY = /^\d{4}-\d{2}-\d{2}$/;

type Body = { code: string; display_name: string; email: string; password: string; sharing: boolean; privacy_agreed: boolean; privacy_version: string };

function keys(variable: string) {
  return JSON.parse(Deno.env.get(variable) || '{}');
}

async function sha256(text: string) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, '0')).join('');
}

Deno.serve(async (request) => {
  const origin = request.headers.get('Origin') || '';
  const headers = new Headers({ 'Cache-Control': 'no-store', 'Content-Type': 'application/json', 'Vary': 'Origin' });
  const reply = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers });
  if (origin && !origins.has(origin)) return reply({ message: 'Origin not allowed.' }, 403);
  if (origin) headers.set('Access-Control-Allow-Origin', origin);
  headers.set('Access-Control-Allow-Headers', 'authorization, x-client-info, apikey, content-type');
  headers.set('Access-Control-Allow-Methods', 'POST, OPTIONS');
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers });
  if (request.method !== 'POST') return reply({ message: 'Method not allowed.' }, 405);

  let body: Body;
  try {
    const text = await request.text();
    if (text.length > 4096) return reply({ message: 'That request is too large.' }, 413);
    body = JSON.parse(text);
  } catch {
    return reply({ message: 'Check the form and try again.' }, 400);
  }
  const code = String(body?.code || '').trim().toUpperCase();
  const name = String(body?.display_name || '').trim().slice(0, 40);
  const email = String(body?.email || '').trim().toLowerCase();
  const password = String(body?.password || '');
  const policy = String(body?.privacy_version || '');
  if (!CODE.test(code)) return reply({ message: 'That class code isn’t right.', code: 'no_class' }, 400);
  if (!name) return reply({ message: 'Type your name.' }, 400);
  if (!EMAIL.test(email)) return reply({ message: 'Type your email address.' }, 400);
  if (password.length < MIN_PASSWORD || password.length > 72) return reply({ message: `Your password needs at least ${MIN_PASSWORD} characters.` }, 400);
  if (body?.privacy_agreed !== true || !POLICY.test(policy)) return reply({ message: 'Tick the box to agree to the privacy policy first.' }, 400);

  try {
    const url = Deno.env.get('SUPABASE_URL');
    const serviceKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY') || keys('SUPABASE_SECRET_KEYS').default;
    if (!url || !serviceKey) throw new Error('Missing database configuration');
    const service = new Headers({ apikey: serviceKey, 'Content-Type': 'application/json' });
    if (!serviceKey.startsWith('sb_secret_')) service.set('Authorization', `Bearer ${serviceKey}`);
    const rpc = async (fn: string, parameters: Record<string, unknown>) => {
      const response = await fetch(`${url}/rest/v1/rpc/${fn}`, { method: 'POST', headers: service, body: JSON.stringify(parameters) });
      if (!response.ok) throw new Error(`${fn} failed (${response.status})`);
      return response.json();
    };

    // A salted hash of the address, only for the per-network limit. The address itself is not kept.
    const ip = (request.headers.get('x-forwarded-for') || '').split(',')[0].trim() || 'unknown';
    const ipHash = await sha256(`${Deno.env.get('CLASS_SIGNUP_SALT') || serviceKey}:${ip}`);

    const check = await rpc('class_signup_check', { p_code: code, p_ip_hash: ipHash });
    if (!check?.ok) {
      const messages: Record<string, [string, number]> = {
        no_class: ['We couldn’t find a class with that code. Check it with your teacher.', 404],
        joining_closed: ['This class isn’t taking new pupils. Ask your teacher to switch joining back on.', 409],
        too_many: ['Lots of accounts have just been made for this class. Wait a little and try again, or ask your teacher.', 429],
      };
      const [message, status] = messages[check?.code] || ['Could not make your account. Try again.', 400];
      return reply({ message, code: check?.code }, status);
    }

    const made = await fetch(`${url}/auth/v1/admin/users`, {
      method: 'POST',
      headers: service,
      body: JSON.stringify({
        email,
        password,
        email_confirm: true, // the point of this function: no confirmation email is sent
        user_metadata: { display_name: name, privacy_version: policy, privacy_age_confirmed: true, joined_with_class_code: true },
      }),
    });
    if (!made.ok) {
      const failure = await made.json().catch(() => null);
      const reason = String(failure?.error_code || failure?.code || failure?.msg || failure?.message || '');
      if (made.status === 422 && /exists|registered/i.test(reason)) {
        return reply({ message: 'You already have an account with this email. Log in instead.', code: 'account_exists' }, 409);
      }
      if (/password/i.test(reason)) return reply({ message: 'Choose a stronger password.', code: 'weak_password' }, 400);
      throw new Error(`Account creation failed (${made.status})`);
    }
    const user = await made.json();
    try {
      const joined = await rpc('class_signup_complete', {
        p_class_id: check.class_id, p_user_id: user.id, p_ip_hash: ipHash, p_sharing: body.sharing === true, p_policy_version: policy,
      });
      return reply(joined);
    } catch (error) {
      // Don't leave an account behind that isn't in the class: the pupil can simply try again.
      await fetch(`${url}/auth/v1/admin/users/${user.id}`, { method: 'DELETE', headers: service }).catch(() => {});
      throw error;
    }
  } catch (error) {
    console.error('Class sign-up failed:', error);
    return reply({ message: 'Could not make your account. Try again in a minute.' }, 500);
  }
});
