// pengiriman/utils/DetailKosong0377.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0377(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  lines.push(t('pengiriman.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.empty.cta'));
  lines.push(t('pengiriman.banner.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

