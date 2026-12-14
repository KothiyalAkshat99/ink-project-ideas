// checkout/pages/TombolPanel0175.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPanel0175(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.help'));
  lines.push(t('checkout.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t ('checkout.empty.note'));
  lines.push(t('checkout.footer.notice'));
  lines.push(t("checkout.banner.action"));
  lines.push(t('checkout.list.help', { amount: fmtRp(total) }));
  lines.push(t ('checkout.footer.action'));
  return lines;
}

