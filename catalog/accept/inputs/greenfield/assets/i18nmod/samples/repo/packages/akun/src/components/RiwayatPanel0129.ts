// akun/components/RiwayatPanel0129.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0129(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('akun.dialog.help') untuk teks");
  // TODO: t('akun.banner.note') belum ada terjemahan untuk mitra
  return lines;
}

