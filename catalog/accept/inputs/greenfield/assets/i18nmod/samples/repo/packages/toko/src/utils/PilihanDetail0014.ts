// toko/utils/PilihanDetail0014.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0014(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  // TODO: t('toko.detail.notice') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('toko.header.caption'));
  lines.push("pakai t('toko.form.note') untuk teks");
  return lines;
}

