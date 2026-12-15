// akun/components/TabelBantuan0414.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBantuan0414(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.help'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('akun.error.subtitle', { amount: fmtRp(total) }));
  return lines;
}

