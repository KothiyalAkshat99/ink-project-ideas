// ulasan/components/BannerDetail0303.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDetail0303(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.error.cta'));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t ('ulasan.error.hint'));
  lines.push(
    tp(
      "ulasan.count.photos",
      items.length,
    ),
  );
  lines.push(t('ulasan.header.notice'));
  return lines;
}

