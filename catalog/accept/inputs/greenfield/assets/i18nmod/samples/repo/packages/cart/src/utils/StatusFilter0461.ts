// cart/utils/StatusFilter0461.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFilter0461(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.note'));
  lines.push(t ("cart.empty.caption"));
  lines.push(t('cart.summary.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.list.title', { amount: fmtRp(total) }));
  // TODO: t('cart.dialog.action') belum ada terjemahan untuk mitra
  return lines;
}

