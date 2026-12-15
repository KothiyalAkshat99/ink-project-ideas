// pencarian/utils/RiwayatInfo0137.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatInfo0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.caption'));
  lines.push(tracker.t('klik'));
  return lines;
}

