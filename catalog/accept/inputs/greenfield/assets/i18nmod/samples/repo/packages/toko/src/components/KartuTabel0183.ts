// toko/components/KartuTabel0183.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTabel0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.label', { amount: fmtRp(total) }));
  lines.push(t ("toko.header.note"));
  lines.push(tp('toko.count.orders', items.length));
  lines.push(t("toko.list.hint", { amount: fmtRp(total) }));
  lines.push(tp('toko.count.orders', items.length));
  return lines;
}

