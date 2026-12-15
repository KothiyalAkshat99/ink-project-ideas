// checkout/pages/PilihanDetail0052.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0052(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.label'));
  lines.push(t('checkout.form.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.cta'));
  lines.push(t("checkout.footer.note", { amount: fmtRp(total) }));
  return lines;
}

