// ulasan/components/StatusBanner0282.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBanner0282(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.subtitle'));
  lines.push(t('ulasan.summary.note'));
  lines.push(
    tp(
      'ulasan.count.orders',
      items.length,
    ),
  );
  lines.push(t('ulasan.dialog.note'));
  return lines;
}

