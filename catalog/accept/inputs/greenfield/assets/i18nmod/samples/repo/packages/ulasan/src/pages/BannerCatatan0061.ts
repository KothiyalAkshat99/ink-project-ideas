// ulasan/pages/BannerCatatan0061.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerCatatan0061(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  lines.push(t('ulasan.error.note'));
  lines.push(
    tp(
      "ulasan.count.items",
      items.length,
    ),
  );
  lines.push(t('ulasan.list.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.notice'));
  lines.push(t('ulasan.banner.cta'));
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  return lines;
}

