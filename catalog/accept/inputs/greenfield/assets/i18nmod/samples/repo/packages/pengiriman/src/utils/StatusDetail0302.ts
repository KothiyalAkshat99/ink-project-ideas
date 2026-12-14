// pengiriman/utils/StatusDetail0302.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0302(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pengiriman.count.reviews', items.length));
  // TODO: t('pengiriman.banner.notice') belum ada terjemahan untuk mitra
  lines.push(tp('pengiriman.count.orders', items.length));
  lines.push(t('pengiriman.form.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.banner.note', { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.header.action'));
  lines.push(t('pengiriman.dialog.label', { amount: fmtRp(total) }));
  return lines;
}

