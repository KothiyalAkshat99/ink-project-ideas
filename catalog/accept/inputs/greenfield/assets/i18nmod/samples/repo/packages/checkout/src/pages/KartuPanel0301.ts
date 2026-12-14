// checkout/pages/KartuPanel0301.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPanel0301(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("checkout.empty.help"));
  lines.push(t('checkout.empty.help', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.hint'));
  lines.push(t("checkout.empty.title"));
  return lines;
}

