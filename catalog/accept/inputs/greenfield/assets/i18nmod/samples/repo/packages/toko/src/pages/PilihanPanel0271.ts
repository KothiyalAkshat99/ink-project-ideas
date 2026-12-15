// toko/pages/PilihanPanel0271.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanPanel0271(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.summary.subtitle'));
  lines.push(t('toko.summary.cta'));
  return lines;
}

