// pencarian/utils/BannerTombol0386.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerTombol0386(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.caption'));
  lines.push(t('pencarian.banner.title'));
  lines.push(
    tp(
      'pencarian.count.orders',
      items.length,
    ),
  );
  return lines;
}

