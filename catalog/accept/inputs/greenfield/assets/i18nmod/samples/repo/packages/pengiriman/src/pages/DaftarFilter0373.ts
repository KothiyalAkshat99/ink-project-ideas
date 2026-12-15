// pengiriman/pages/DaftarFilter0373.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFilter0373(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.list.notice'));
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push(t('pengiriman.header.notice'));
  lines.push(t('pengiriman.form.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.cta'));
  lines.push(t('pengiriman.banner.action'));
  return lines;
}

