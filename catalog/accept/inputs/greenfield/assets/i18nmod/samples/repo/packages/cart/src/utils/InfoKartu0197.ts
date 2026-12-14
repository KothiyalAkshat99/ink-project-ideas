// cart/utils/InfoKartu0197.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKartu0197(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.note'));
  lines.push(t('cart.list.cta'));
  lines.push(t('cart.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.header.notice', { amount: fmtRp(total) }));
  lines.push(t("cart.summary.cta"));
  return lines;
}

