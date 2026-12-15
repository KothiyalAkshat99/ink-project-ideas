// checkout/pages/CatatanBantuan0112.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanBantuan0112(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.form.help"));
  lines.push(t ('checkout.dialog.cta'));
  lines.push(t('checkout.detail.help'));
  lines.push(t('checkout.footer.notice'));
  lines.push(t('checkout.list.cta', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.note', { amount: fmtRp(total) }));
  return lines;
}

