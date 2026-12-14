// cart/pages/TombolDialog0052.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0052(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.header.title", { amount: fmtRp(total) }));
  lines.push("pakai t('cart.list.title') untuk teks");
  lines.push(t('cart.dialog.help'));
  return lines;
}

