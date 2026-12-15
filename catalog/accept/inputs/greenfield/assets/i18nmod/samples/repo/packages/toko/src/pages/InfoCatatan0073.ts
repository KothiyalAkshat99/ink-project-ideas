// toko/pages/InfoCatatan0073.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoCatatan0073(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t('toko.error.title', { amount: fmtRp(total) }));
  lines.push(t('toko.footer.help'));
  return lines;
}

