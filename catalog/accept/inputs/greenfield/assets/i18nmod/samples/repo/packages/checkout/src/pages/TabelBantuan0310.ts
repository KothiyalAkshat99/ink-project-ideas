// checkout/pages/TabelBantuan0310.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBantuan0310(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t ('checkout.empty.caption'));
  lines.push(t('checkout.detail.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.note'));
  lines.push(t("checkout.footer.title", { amount: fmtRp(total) }));
  return lines;
}

