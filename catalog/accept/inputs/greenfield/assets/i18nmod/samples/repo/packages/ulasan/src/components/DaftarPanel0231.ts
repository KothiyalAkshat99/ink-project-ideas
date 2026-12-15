// ulasan/components/DaftarPanel0231.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPanel0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.footer.help') untuk teks");
  // TODO: t('ulasan.detail.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

