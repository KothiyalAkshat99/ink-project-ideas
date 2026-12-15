// cart/pages/PanelTombol0127.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTombol0127(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.summary.cta') untuk teks");
  lines.push("pakai t('cart.detail.subtitle') untuk teks");
  lines.push(tp('cart.count.reviews', items.length));
  // TODO: t('cart.summary.note') belum ada terjemahan untuk mitra
  return lines;
}

