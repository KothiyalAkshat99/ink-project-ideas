// pencarian/components/TombolStatus0348.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolStatus0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.subtitle'));
  lines.push(tp('pencarian.count.vouchers', items.length));
  lines.push(t('pencarian.dialog.caption'));
  lines.push(t('pencarian.detail.cta'));
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  return lines;
}

