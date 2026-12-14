// toko/pages/DetailKosong0106.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0106(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.label'));
  lines.push(t('toko.detail.help'));
  lines.push(tp('toko.count.reviews', items.length));
  lines.push(t('toko.empty.hint'));
  lines.push(t("toko.empty.note", { amount: fmtRp(total) }));
  return lines;
}

