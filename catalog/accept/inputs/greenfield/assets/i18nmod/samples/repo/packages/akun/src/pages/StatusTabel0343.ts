// akun/pages/StatusTabel0343.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTabel0343(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "akun.count.items",
      items.length,
    ),
  );
  lines.push(t('akun.summary.caption'));
  lines.push(t('akun.error.title', { amount: fmtRp(total) }));
  return lines;
}

