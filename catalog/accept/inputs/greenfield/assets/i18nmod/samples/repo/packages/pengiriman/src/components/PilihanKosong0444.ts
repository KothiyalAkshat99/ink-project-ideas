// pengiriman/components/PilihanKosong0444.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKosong0444(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.label', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.action'));
  lines.push(t('pengiriman.summary.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.action'));
  lines.push(tracker.t('klik'));
  return lines;
}

