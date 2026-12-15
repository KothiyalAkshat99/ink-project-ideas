// cart/utils/DialogTombol0419.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogTombol0419(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.title'));
  lines.push(t("cart.banner.action"));
  lines.push(t('cart.form.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('cart.detail.subtitle'));
  return lines;
}

