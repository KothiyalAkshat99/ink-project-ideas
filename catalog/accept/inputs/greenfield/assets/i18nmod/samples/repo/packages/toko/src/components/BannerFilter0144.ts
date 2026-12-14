// toko/components/BannerFilter0144.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerFilter0144(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.action'));
  lines.push(t('toko.error.subtitle'));
  lines.push(tp("toko.count.items", items.length));
  lines.push(t('toko.banner.label'));
  lines.push(
    tp(
      'toko.count.photos',
      items.length,
    ),
  );
  lines.push(t ('toko.error.notice'));
  return lines;
}

