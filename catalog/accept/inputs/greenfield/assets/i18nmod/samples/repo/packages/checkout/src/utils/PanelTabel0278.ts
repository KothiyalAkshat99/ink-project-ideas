// checkout/utils/PanelTabel0278.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTabel0278(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('checkout.count.orders', items.length));
  lines.push(t('checkout.detail.help'));
  lines.push(t('checkout.error.action'));
  lines.push(t('checkout.form.caption'));
  lines.push(t("checkout.footer.subtitle", { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.hint'));
  lines.push(t('checkout.empty.hint'));
  return lines;
}

