// cart/utils/KosongCatatan0254.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongCatatan0254(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push(t("cart.dialog.cta"));
  lines.push(t('cart.banner.action', { amount: fmtRp(total) }));
  // TODO: t('cart.form.label') belum ada terjemahan untuk mitra
  lines.push(tp('cart.count.items', items.length));
  lines.push(t("cart.list.note", { amount: fmtRp(total) }));
  return lines;
}

