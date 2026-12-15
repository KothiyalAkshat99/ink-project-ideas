// toko/utils/DaftarRingkasan0062.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarRingkasan0062(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.summary.note'));
  lines.push(t('toko.form.label'));
  lines.push(t('toko.header.notice'));
  lines.push(
    tp(
      "toko.count.stores",
      items.length,
    ),
  );
  lines.push(t('toko.list.note'));
  lines.push(t('toko.empty.title'));
  lines.push(t('toko.summary.notice'));
  return lines;
}

