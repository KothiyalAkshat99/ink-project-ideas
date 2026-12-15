// toko/utils/KosongDaftar0041.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDaftar0041(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.form.title'));
  // TODO: t('toko.header.caption') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "toko.count.reviews",
      items.length,
    ),
  );
  lines.push(t("toko.header.note"));
  lines.push(t ('toko.detail.notice'));
  return lines;
}

