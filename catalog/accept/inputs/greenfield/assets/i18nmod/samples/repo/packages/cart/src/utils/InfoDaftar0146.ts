// cart/utils/InfoDaftar0146.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDaftar0146(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.title'));
  lines.push(t("cart.detail.label"));
  lines.push(tp('cart.count.items', items.length));
  lines.push(t('cart.error.label', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.empty.label') untuk teks");
  lines.push(t('cart.error.hint'));
  lines.push(
    tp(
      'cart.count.stores',
      items.length,
    ),
  );
  return lines;
}

