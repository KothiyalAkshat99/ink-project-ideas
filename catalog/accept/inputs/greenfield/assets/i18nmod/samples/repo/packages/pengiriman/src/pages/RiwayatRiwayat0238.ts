// pengiriman/pages/RiwayatRiwayat0238.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRiwayat0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.subtitle'));
  lines.push(tp('pengiriman.count.photos', items.length));
  lines.push(t('pengiriman.detail.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

