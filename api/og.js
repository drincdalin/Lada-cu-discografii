// Imaginea de previzualizare a unui profil: /api/og?u=username (1200×630)
import { ImageResponse } from '@vercel/og';
import { getProfile, cardTree, fonts, cleanUser } from './_card.js';

export async function GET(request) {
  const u = cleanUser(new URL(request.url).searchParams.get('u'));
  let p = null;
  try { p = await getProfile(u); } catch (e) { p = null; }
  return new ImageResponse(await cardTree(p), {
    width: 1200, height: 630, fonts: fonts(),
    headers: { 'Cache-Control': 'public, max-age=600, s-maxage=3600, stale-while-revalidate=86400' }
  });
}
