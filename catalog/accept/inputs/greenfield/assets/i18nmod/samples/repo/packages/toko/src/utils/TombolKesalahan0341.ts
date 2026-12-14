// toko/utils/TombolKesalahan0341.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0341(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.error.cta'));
  // TODO: t('toko.detail.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  lines.push(t('toko.banner.help'));
  lines.push(t('toko.summary.caption'));
  // TODO: t('toko.detail.title') belum ada terjemahan untuk mitra
  lines.push(t('toko.error.title'));
  return lines;
}

