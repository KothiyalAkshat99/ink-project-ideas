// checkout/pages/StatusPilihan0313.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPilihan0313(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.label'));
  lines.push(t('checkout.summary.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.hint', { amount: fmtRp(total) }));
  lines.push(t("checkout.form.title", { amount: fmtRp(total) }));
  lines.push(t("checkout.header.hint"));
  lines.push(t('checkout.footer.cta'));
  lines.push(t('checkout.summary.action'));
  return lines;
}

