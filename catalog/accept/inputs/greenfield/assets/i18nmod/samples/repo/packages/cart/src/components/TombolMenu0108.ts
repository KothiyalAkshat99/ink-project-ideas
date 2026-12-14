// cart/components/TombolMenu0108.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolMenu0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.help'));
  lines.push(t('cart.banner.title', { amount: fmtRp(total) }));
  lines.push(t('cart.list.title', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.title', { amount: fmtRp(total) }));
  lines.push(t("cart.summary.action"));
  return lines;
}

