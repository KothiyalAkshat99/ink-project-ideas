// checkout/pages/KesalahanBantuan0088.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0088(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.action'));
  lines.push(t("checkout.form.help", { amount: fmtRp(total) }));
  lines.push(t('checkout.error.notice'));
  lines.push(t('checkout.empty.note', { amount: fmtRp(total) }));
  return lines;
}

