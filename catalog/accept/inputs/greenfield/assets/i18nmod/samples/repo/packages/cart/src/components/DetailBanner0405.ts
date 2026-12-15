// cart/components/DetailBanner0405.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0405(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.dialog.notice'));
  lines.push(t("cart.form.subtitle", { amount: fmtRp(total) }));
  lines.push(t ('cart.list.hint'));
  return lines;
}

