// pengiriman/components/RingkasanFormulir0315.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFormulir0315(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.header.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.label', { amount: fmtRp(total) }));
  return lines;
}

