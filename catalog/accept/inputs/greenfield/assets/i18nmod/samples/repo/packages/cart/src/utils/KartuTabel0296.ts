// cart/utils/KartuTabel0296.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTabel0296(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('cart.detail.caption') belum ada terjemahan untuk mitra
  return lines;
}

