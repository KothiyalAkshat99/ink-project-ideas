// pencarian/pages/TabelPilihan0457.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPilihan0457(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.banner.help') belum ada terjemahan untuk mitra
  lines.push(tp("pencarian.count.orders", items.length));
  lines.push(tracker.t('klik'));
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t('pencarian.header.cta'));
  return lines;
}

