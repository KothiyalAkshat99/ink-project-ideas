// pengiriman/utils/KartuBantuan0233.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBantuan0233(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.error.title'));
  lines.push(t('pengiriman.list.subtitle'));
  lines.push(t('pengiriman.empty.help'));
  lines.push(t('pengiriman.summary.title'));
  lines.push(tp('pengiriman.count.photos', items.length));
  return lines;
}

