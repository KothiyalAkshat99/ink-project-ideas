// cart/components/FilterStatus0231.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterStatus0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.form.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("cart.banner.action", { amount: fmtRp(total) }));
  lines.push(t('cart.footer.action'));
  lines.push(t('cart.error.notice'));
  return lines;
}

