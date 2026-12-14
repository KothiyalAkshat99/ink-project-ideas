// pengiriman/utils/FilterKesalahan0467.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKesalahan0467(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("pengiriman.count.photos", items.length));
  lines.push(t('pengiriman.header.notice'));
  lines.push(t('pengiriman.header.caption'));
  return lines;
}

