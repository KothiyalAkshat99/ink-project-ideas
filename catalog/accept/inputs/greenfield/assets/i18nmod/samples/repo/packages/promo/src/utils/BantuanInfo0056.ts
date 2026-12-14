// promo/utils/BantuanInfo0056.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanInfo0056(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.header.action') untuk teks");
  // TODO: t('promo.header.cta') belum ada terjemahan untuk mitra
  return lines;
}

