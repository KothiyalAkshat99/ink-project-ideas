// toko/components/InfoInfo0411.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0411(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.help'));
  // TODO: t('toko.list.action') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "toko.count.items",
      items.length,
    ),
  );
  lines.push(t('toko.empty.label'));
  lines.push(tp('toko.count.items', items.length));
  lines.push(tp('toko.count.items', items.length));
  lines.push(t('toko.summary.cta'));
  return lines;
}

