// promo/utils/KosongPanel0464.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0464(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.header.cta') belum ada terjemahan untuk mitra
  // TODO: t('promo.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

