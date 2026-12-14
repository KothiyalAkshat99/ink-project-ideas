// checkout/pages/MenuTabel0004.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTabel0004(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.notice'));
  lines.push(t ('checkout.error.cta'));
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('checkout.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.title'));
  return lines;
}

