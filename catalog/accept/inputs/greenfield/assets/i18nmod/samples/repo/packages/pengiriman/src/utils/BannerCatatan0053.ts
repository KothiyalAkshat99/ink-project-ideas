// pengiriman/utils/BannerCatatan0053.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerCatatan0053(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.error.help"));
  lines.push(t('pengiriman.header.hint'));
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(
    tp(
      'pengiriman.count.photos',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.note'));
  lines.push(tp('pengiriman.count.reviews', items.length));
  return lines;
}

