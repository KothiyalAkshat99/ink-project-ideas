// toko/components/PilihanRiwayat0111.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0111(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "toko.count.stores",
      items.length,
    ),
  );
  // TODO: t('toko.dialog.hint') belum ada terjemahan untuk mitra
  lines.push("pakai t('toko.error.caption') untuk teks");
  lines.push(t('toko.list.note'));
  lines.push(t ('toko.header.cta'));
  return lines;
}

