// toko/components/DaftarFilter0132.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFilter0132(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.list.note', { amount: fmtRp(total) }));
  lines.push(t('toko.error.help'));
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t('toko.empty.label'));
  lines.push(t('toko.footer.label'));
  return lines;
}

