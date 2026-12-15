// akun/components/DetailTabel0309.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailTabel0309(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.title'));
  lines.push(t('akun.error.action'));
  lines.push(t('akun.detail.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.vouchers',
      items.length,
    ),
  );
  lines.push(
    tp(
      'akun.count.reviews',
      items.length,
    ),
  );
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t('akun.banner.note'));
  return lines;
}

