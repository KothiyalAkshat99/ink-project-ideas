// cart/utils/KesalahanDetail0278.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDetail0278(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.caption', { amount: fmtRp(total) }));
  lines.push(t ('cart.error.cta'));
  lines.push(t("cart.summary.caption"));
  lines.push(t('cart.form.label'));
  lines.push(t('cart.form.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.banner.hint'));
  return lines;
}

