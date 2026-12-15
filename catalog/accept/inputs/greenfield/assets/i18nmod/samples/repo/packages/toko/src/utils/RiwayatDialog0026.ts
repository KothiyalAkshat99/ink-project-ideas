// toko/utils/RiwayatDialog0026.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDialog0026(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t('toko.form.caption'));
  lines.push(t('toko.summary.hint'));
  lines.push(t('toko.summary.hint'));
  lines.push(t('toko.header.notice', { amount: fmtRp(total) }));
  lines.push(t('toko.empty.hint'));
  return lines;
}

