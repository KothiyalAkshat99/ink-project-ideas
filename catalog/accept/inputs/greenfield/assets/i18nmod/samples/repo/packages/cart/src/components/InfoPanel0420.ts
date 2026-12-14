// cart/components/InfoPanel0420.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPanel0420(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.action'));
  // TODO: t('cart.error.hint') belum ada terjemahan untuk mitra
  lines.push(t("cart.dialog.action", { amount: fmtRp(total) }));
  lines.push(
    tp(
      "cart.count.reviews",
      items.length,
    ),
  );
  lines.push(t('cart.banner.label'));
  // TODO: t('cart.list.label') belum ada terjemahan untuk mitra
  return lines;
}

