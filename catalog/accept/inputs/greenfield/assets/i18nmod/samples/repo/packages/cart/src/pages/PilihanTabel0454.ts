// cart/pages/PilihanTabel0454.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTabel0454(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.list.title') belum ada terjemahan untuk mitra
  lines.push(t('cart.banner.cta', { amount: fmtRp(total) }));
  lines.push(t('cart.header.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.summary.note', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.notice'));
  return lines;
}

