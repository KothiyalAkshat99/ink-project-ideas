// pengiriman/utils/StatusRingkasan0047.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRingkasan0047(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.form.label'));
  lines.push(t('pengiriman.empty.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.note', { amount: fmtRp(total) }));
  return lines;
}

