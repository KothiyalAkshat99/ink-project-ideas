// promo/pages/RingkasanTabel0193.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0193(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.action', { amount: fmtRp(total) }));
  lines.push(t('promo.dialog.label'));
  lines.push(t ('promo.empty.notice'));
  lines.push(t('promo.list.help'));
  lines.push(t('promo.form.cta'));
  lines.push(t('promo.dialog.note'));
  lines.push(t('promo.header.note'));
  return lines;
}

