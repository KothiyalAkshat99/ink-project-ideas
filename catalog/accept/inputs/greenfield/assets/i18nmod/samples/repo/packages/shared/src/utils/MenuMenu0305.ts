// shared/utils/MenuMenu0305.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0305(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.title'));
  lines.push(t('shared.summary.hint'));
  lines.push(
    tp(
      'shared.count.orders',
      items.length,
    ),
  );
  lines.push(t('shared.list.caption', { amount: fmtRp(total) }));
  return lines;
}

