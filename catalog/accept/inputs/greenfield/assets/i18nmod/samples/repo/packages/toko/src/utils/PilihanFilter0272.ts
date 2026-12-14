// toko/utils/PilihanFilter0272.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFilter0272(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('toko.header.label') untuk teks");
  lines.push(t('toko.empty.hint'));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  lines.push(t("toko.detail.subtitle", { amount: fmtRp(total) }));
  lines.push(t('toko.empty.label'));
  lines.push(t('toko.summary.note', { amount: fmtRp(total) }));
  // TODO: t('toko.list.label') belum ada terjemahan untuk mitra
  return lines;
}

