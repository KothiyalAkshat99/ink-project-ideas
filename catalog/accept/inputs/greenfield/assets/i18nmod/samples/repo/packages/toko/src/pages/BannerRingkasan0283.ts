// toko/pages/BannerRingkasan0283.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRingkasan0283(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.dialog.cta'));
  lines.push(t('toko.summary.caption'));
  lines.push(t('toko.error.label'));
  lines.push(t('toko.banner.help'));
  lines.push(t('toko.error.caption'));
  return lines;
}

