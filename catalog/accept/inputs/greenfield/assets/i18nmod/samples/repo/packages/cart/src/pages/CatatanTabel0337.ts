// cart/pages/CatatanTabel0337.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanTabel0337(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.caption", { amount: fmtRp(total) }));
  lines.push(t("cart.summary.help", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'cart.count.items',
      items.length,
    ),
  );
  lines.push(t('cart.error.caption', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.detail.note') untuk teks");
  return lines;
}

