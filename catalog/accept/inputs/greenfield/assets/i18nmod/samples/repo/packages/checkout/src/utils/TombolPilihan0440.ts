// checkout/utils/TombolPilihan0440.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPilihan0440(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.stores',
      items.length,
    ),
  );
  lines.push(t('checkout.banner.caption'));
  lines.push(t('checkout.form.cta'));
  lines.push(t('checkout.list.help'));
  lines.push(t("checkout.footer.action", { amount: fmtRp(total) }));
  lines.push(t('checkout.error.subtitle'));
  lines.push(t("checkout.list.label", { amount: fmtRp(total) }));
  return lines;
}

