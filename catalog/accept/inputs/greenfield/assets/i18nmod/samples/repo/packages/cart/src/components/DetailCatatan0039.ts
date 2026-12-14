// cart/components/DetailCatatan0039.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0039(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.empty.label", { amount: fmtRp(total) }));
  lines.push(t('cart.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.caption'));
  lines.push(t('cart.banner.label'));
  lines.push(t('cart.dialog.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.list.label', { amount: fmtRp(total) }));
  return lines;
}

