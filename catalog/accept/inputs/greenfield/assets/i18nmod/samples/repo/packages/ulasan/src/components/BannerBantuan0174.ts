// ulasan/components/BannerBantuan0174.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBantuan0174(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'ulasan.count.stores',
      items.length,
    ),
  );
  lines.push(t('ulasan.detail.cta', { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.orders', items.length));
  lines.push(t("ulasan.summary.action"));
  lines.push(
    tp(
      'ulasan.count.orders',
      items.length,
    ),
  );
  return lines;
}

