// toko/pages/MenuFilter0019.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFilter0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t('toko.banner.caption'));
  lines.push(tp('toko.count.photos', items.length));
  lines.push(t('toko.error.help'));
  lines.push(t('toko.footer.note'));
  return lines;
}

