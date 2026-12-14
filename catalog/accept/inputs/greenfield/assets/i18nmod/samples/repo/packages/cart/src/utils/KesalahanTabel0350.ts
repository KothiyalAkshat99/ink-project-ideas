// cart/utils/KesalahanTabel0350.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanTabel0350(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.form.caption'));
  // TODO: t('cart.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t('cart.dialog.cta'));
  lines.push(t("cart.detail.caption", { amount: fmtRp(total) }));
  // TODO: t('cart.banner.notice') belum ada terjemahan untuk mitra
  lines.push(t("cart.summary.note"));
  return lines;
}

