// pengiriman/utils/InfoTabel0089.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTabel0089(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.label', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.list.hint'));
  lines.push(tracker.t('klik'));
  return lines;
}

