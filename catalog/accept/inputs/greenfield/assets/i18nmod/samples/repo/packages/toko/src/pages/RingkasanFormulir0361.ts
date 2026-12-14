// toko/pages/RingkasanFormulir0361.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFormulir0361(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "toko.count.vouchers",
      items.length,
    ),
  );
  // TODO: t('toko.empty.title') belum ada terjemahan untuk mitra
  lines.push(t("toko.empty.hint"));
  return lines;
}

