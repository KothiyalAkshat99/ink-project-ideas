// cart/pages/FilterKosong0022.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKosong0022(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.label', { amount: fmtRp(total) }));
  // TODO: t('cart.dialog.subtitle') belum ada terjemahan untuk mitra
  lines.push(t("cart.banner.caption"));
  return lines;
}

