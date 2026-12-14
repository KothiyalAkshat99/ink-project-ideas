// cart/pages/DetailKartu0463.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKartu0463(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.label'));
  lines.push(t("cart.header.caption"));
  lines.push(t('cart.banner.notice'));
  lines.push("pakai t('cart.empty.subtitle') untuk teks");
  lines.push(t('cart.empty.note'));
  lines.push(t('cart.form.caption', { amount: fmtRp(total) }));
  return lines;
}

