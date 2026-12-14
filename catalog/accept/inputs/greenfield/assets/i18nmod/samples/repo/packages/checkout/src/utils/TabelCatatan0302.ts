// checkout/utils/TabelCatatan0302.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelCatatan0302(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.empty.subtitle"));
  lines.push(t('checkout.form.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.cta'));
  lines.push(t('checkout.footer.label'));
  lines.push(t('checkout.footer.caption'));
  return lines;
}

