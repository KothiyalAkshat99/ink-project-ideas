// ulasan/pages/StatusKosong0178.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKosong0178(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.detail.notice'));
  lines.push(t("ulasan.list.hint"));
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  lines.push(
    tp(
      'ulasan.count.orders',
      items.length,
    ),
  );
  return lines;
}

