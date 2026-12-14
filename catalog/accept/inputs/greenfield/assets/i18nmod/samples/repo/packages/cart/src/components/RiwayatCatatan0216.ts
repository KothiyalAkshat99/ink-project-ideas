// cart/components/RiwayatCatatan0216.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatCatatan0216(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.hint'));
  lines.push(t('cart.header.title', { amount: fmtRp(total) }));
  // TODO: t('cart.list.cta') belum ada terjemahan untuk mitra
  return lines;
}

