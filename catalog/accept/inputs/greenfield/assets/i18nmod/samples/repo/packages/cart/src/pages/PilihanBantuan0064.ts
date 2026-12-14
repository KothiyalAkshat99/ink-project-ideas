// cart/pages/PilihanBantuan0064.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0064(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.notice'));
  lines.push(t("cart.dialog.hint", { amount: fmtRp(total) }));
  lines.push(t('cart.header.notice'));
  lines.push(tp('cart.count.reviews', items.length));
  // TODO: t('cart.error.subtitle') belum ada terjemahan untuk mitra
  // TODO: t('cart.error.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

