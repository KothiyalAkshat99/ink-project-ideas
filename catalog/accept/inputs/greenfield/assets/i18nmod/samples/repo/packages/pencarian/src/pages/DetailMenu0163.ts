// pencarian/pages/DetailMenu0163.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailMenu0163(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pencarian.detail.subtitle'));
  lines.push(t ('pencarian.list.note'));
  lines.push(t('pencarian.empty.hint'));
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pencarian.header.action'));
  return lines;
}

