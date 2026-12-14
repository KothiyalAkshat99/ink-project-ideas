// pengiriman/pages/RiwayatFilter0169.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFilter0169(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.note'));
  lines.push(t('pengiriman.error.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.header.caption'));
  // TODO: t('pengiriman.summary.label') belum ada terjemahan untuk mitra
  return lines;
}

