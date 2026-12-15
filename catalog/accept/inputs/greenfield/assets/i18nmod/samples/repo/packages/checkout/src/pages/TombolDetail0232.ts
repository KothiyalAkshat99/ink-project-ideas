// checkout/pages/TombolDetail0232.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDetail0232(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  lines.push(t('checkout.form.label', { amount: fmtRp(total) }));
  lines.push(t("checkout.footer.note"));
  lines.push(t('checkout.dialog.subtitle'));
  return lines;
}

