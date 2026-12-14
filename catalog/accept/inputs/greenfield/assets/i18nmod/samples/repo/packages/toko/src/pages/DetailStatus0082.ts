// toko/pages/DetailStatus0082.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailStatus0082(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("toko.count.photos", items.length));
  lines.push(t('toko.empty.label'));
  lines.push(t('toko.dialog.note'));
  lines.push(t('toko.detail.cta', { amount: fmtRp(total) }));
  lines.push(t ("toko.list.title"));
  lines.push(t('toko.header.action'));
  return lines;
}

