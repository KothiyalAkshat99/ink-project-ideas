// toko/pages/KesalahanTombol0424.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanTombol0424(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.note', { amount: fmtRp(total) }));
  lines.push(t('toko.list.label', { amount: fmtRp(total) }));
  return lines;
}

