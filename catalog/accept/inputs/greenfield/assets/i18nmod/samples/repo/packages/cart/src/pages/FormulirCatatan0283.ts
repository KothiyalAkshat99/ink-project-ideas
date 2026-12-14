// cart/pages/FormulirCatatan0283.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0283(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tp('cart.count.reviews', items.length));
  lines.push(t('cart.detail.notice'));
  lines.push(t('cart.header.notice'));
  lines.push("pakai t('cart.banner.action') untuk teks");
  return lines;
}

