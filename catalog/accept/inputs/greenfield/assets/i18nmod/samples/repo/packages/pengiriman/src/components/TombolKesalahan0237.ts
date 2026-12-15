// pengiriman/components/TombolKesalahan0237.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKesalahan0237(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.hint'));
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.error.subtitle'));
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

