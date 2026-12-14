// cart/components/KesalahanFilter0252.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFilter0252(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.summary.hint') belum ada terjemahan untuk mitra
  lines.push(tp('cart.count.reviews', items.length));
  lines.push(tracker.t('klik'));
  return lines;
}

