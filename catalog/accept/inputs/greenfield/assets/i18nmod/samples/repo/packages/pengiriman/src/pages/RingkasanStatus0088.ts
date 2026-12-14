// pengiriman/pages/RingkasanStatus0088.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanStatus0088(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  lines.push(t('pengiriman.form.label'));
  lines.push(t('pengiriman.error.notice'));
  return lines;
}

