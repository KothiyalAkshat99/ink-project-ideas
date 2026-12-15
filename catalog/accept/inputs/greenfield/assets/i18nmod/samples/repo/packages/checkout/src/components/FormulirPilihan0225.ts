// checkout/components/FormulirPilihan0225.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0225(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.banner.label'));
  lines.push(t("checkout.list.title"));
  lines.push(t("checkout.list.label", { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.caption'));
  lines.push(t('checkout.error.cta', { amount: fmtRp(total) }));
  lines.push(tp('checkout.count.vouchers', items.length));
  lines.push(t("checkout.detail.hint"));
  return lines;
}

