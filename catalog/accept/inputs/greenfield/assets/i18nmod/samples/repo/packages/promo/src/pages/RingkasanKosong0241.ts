// promo/pages/RingkasanKosong0241.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.error.note') belum ada terjemahan untuk mitra
  // TODO: t('promo.error.notice') belum ada terjemahan untuk mitra
  // TODO: t('promo.detail.title') belum ada terjemahan untuk mitra
  // TODO: t('promo.banner.caption') belum ada terjemahan untuk mitra
  return lines;
}

