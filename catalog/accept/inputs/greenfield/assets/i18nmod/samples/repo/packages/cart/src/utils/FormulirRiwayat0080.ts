// cart/utils/FormulirRiwayat0080.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRiwayat0080(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.dialog.action"));
  lines.push(tp('cart.count.items', items.length));
  lines.push(t("cart.banner.note"));
  lines.push(t ('cart.header.cta'));
  return lines;
}

