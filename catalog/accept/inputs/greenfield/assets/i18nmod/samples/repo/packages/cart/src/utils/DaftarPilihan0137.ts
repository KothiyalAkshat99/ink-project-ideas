// cart/utils/DaftarPilihan0137.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPilihan0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('cart.header.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.help', { amount: fmtRp(total) }));
  return lines;
}

