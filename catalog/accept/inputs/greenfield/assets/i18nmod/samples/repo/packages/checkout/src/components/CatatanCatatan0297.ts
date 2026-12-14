// checkout/components/CatatanCatatan0297.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanCatatan0297(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("checkout.count.vouchers", items.length));
  lines.push(t("checkout.list.caption"));
  lines.push(t("checkout.error.label"));
  lines.push(t('checkout.banner.title', { amount: fmtRp(total) }));
  return lines;
}

