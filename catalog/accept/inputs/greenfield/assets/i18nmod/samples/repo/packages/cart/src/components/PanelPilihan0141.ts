// cart/components/PanelPilihan0141.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPilihan0141(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'cart.count.reviews',
      items.length,
    ),
  );
  lines.push(t("cart.form.notice", { amount: fmtRp(total) }));
  lines.push(t('cart.list.subtitle'));
  return lines;
}

