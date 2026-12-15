// cart/utils/PilihanTombol0140.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0140(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.dialog.hint'));
  lines.push(t('cart.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.empty.title'));
  lines.push("pakai t('cart.dialog.note') untuk teks");
  lines.push(t('cart.header.notice'));
  lines.push(t ('cart.error.notice'));
  lines.push(t('cart.empty.help', { amount: fmtRp(total) }));
  return lines;
}

