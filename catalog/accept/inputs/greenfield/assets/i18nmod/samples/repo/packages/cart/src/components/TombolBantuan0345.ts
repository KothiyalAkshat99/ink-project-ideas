// cart/components/TombolBantuan0345.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0345(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.title'));
  lines.push(t('errors.payment.' + status));
  lines.push("pakai t('cart.detail.note') untuk teks");
  lines.push(t('cart.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.hint'));
  return lines;
}

