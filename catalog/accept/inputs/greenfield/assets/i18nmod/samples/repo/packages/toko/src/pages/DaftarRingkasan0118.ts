// toko/pages/DaftarRingkasan0118.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRingkasan0118(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t('toko.summary.cta'));
  lines.push(t('toko.footer.hint'));
  return lines;
}

