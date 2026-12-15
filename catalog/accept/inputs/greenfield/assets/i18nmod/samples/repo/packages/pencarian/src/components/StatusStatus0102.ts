// pencarian/components/StatusStatus0102.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0102(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.action'));
  lines.push(t('pencarian.summary.note'));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  return lines;
}

