// toko/pages/DaftarCatatan0217.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0217(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.error.cta'));
  lines.push(t('toko.header.subtitle'));
  lines.push("pakai t('toko.error.caption') untuk teks");
  lines.push(t('toko.empty.cta'));
  return lines;
}

