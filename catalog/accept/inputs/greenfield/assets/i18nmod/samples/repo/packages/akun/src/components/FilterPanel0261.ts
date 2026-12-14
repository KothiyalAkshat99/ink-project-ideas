// akun/components/FilterPanel0261.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPanel0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.notice', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  return lines;
}

