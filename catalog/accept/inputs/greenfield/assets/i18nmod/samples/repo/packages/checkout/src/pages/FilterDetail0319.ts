// checkout/pages/FilterDetail0319.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDetail0319(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.footer.title"));
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.subtitle'));
  return lines;
}

