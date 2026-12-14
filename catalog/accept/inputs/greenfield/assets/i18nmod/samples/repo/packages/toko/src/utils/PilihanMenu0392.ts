// toko/utils/PilihanMenu0392.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanMenu0392(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.notice'));
  lines.push(t('toko.detail.help', { amount: fmtRp(total) }));
  lines.push(t('toko.header.title'));
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t("toko.banner.action", { amount: fmtRp(total) }));
  lines.push(t ('toko.header.subtitle'));
  lines.push(t('toko.header.caption'));
  return lines;
}

