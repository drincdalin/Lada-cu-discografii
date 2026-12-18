// Imaginile unui profil:
//   /api/og?u=username                       previzualizarea link-ului (1200×630), pentru WhatsApp, Discord etc.
//   /api/og?u=username&f=post|story&i=sfbtr   card pentru Instagram (4:5 sau 9:16), cu ce a ales omul
//   &l=en                                     textele cardului în engleză
// Dacă vine antetul x-lada-token (sesiunea proprietarului), cardul arată și ce e privat, dar nu se salvează în cache.
import { ImageResponse } from '@vercel/og';
import { getProfile, cardTree, fonts, cleanUser } from './_card.js';
import { shareTree } from './_share.js';

export async function GET(request) {
  const q = new URL(request.url).searchParams;
  const u = cleanUser(q.get('u'));
  const f = ['post', 'story'].includes(q.get('f')) ? q.get('f') : 'link';
  const lang = q.get('l') === 'en' ? 'en' : 'ro';
  const tk = request.headers.get('x-lada-token') || '';
  const token = /^[\w-]+\.[\w-]+\.[\w-]+$/.test(tk) ? tk : null;
  let p = null;
  try { p = await getProfile(u, token); } catch (e) { p = null; }
  const cache = token ? 'private, no-store' : 'public, max-age=600, s-maxage=3600, stale-while-revalidate=86400';
  let res;
  if (f === 'link' || !p) res = new ImageResponse(await cardTree(p, lang), { width: 1200, height: 630, fonts: fonts(), emoji: 'twemoji' });
  else {
    const inc = new Set(String(q.get('i') || 'sfb').replace(/[^sfbtr]/g, '').split(''));
    res = new ImageResponse(await shareTree(p, f, inc, lang), { width: 1080, height: f === 'story' ? 1920 : 1350, fonts: fonts(), emoji: 'twemoji' });
  }
  // biblioteca pune singură „cache un an”; îl înlocuiesc (cardurile se schimbă, iar cele cu token sunt private)
  res.headers.set('Cache-Control', cache);
  if (token) res.headers.set('Vary', 'x-lada-token');
  return res;
}
