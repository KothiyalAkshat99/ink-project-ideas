// pengiriman/utils/InfoInfo0161.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0161(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pengiriman.count.orders', items.length));
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t('pengiriman.header.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

