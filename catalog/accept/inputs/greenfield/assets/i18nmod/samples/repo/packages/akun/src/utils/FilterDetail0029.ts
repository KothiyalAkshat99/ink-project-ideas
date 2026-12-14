// akun/utils/FilterDetail0029.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDetail0029(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('akun.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  return lines;
}

