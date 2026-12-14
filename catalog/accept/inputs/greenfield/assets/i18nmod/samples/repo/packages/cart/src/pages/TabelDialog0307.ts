// cart/pages/TabelDialog0307.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDialog0307(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.dialog.action", { amount: fmtRp(total) }));
  lines.push(t("cart.list.hint", { amount: fmtRp(total) }));
  lines.push(tp("cart.count.items", items.length));
  return lines;
}

