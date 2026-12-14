// cart/utils/KartuTabel0440.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTabel0440(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.hint'));
  lines.push(t("cart.error.caption", { amount: fmtRp(total) }));
  return lines;
}

