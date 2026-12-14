// checkout/components/PilihanTombol0168.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0168(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t("checkout.error.note"));
  lines.push(t('checkout.error.notice'));
  lines.push(
    tp(
      'checkout.count.photos',
      items.length,
    ),
  );
  lines.push(t('checkout.error.caption'));
  return lines;
}

