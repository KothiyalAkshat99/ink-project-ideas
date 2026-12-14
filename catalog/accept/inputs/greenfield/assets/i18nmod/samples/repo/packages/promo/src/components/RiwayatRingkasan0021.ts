// promo/components/RiwayatRingkasan0021.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRingkasan0021(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.footer.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

