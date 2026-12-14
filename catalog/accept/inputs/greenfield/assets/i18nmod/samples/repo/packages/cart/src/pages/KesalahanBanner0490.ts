// cart/pages/KesalahanBanner0490.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0490(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

