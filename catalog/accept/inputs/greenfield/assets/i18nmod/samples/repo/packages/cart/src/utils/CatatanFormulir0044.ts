// cart/utils/CatatanFormulir0044.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFormulir0044(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.error.label"));
  lines.push(t("cart.list.subtitle"));
  lines.push(
    tp(
      'cart.count.reviews',
      items.length,
    ),
  );
  lines.push(t('cart.error.help'));
  return lines;
}

