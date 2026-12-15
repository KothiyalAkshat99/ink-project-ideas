// akun/components/DaftarDetail0048.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDetail0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.label'));
  lines.push(t('akun.banner.caption'));
  lines.push(t('akun.list.label'));
  lines.push(t('akun.banner.title'));
  lines.push(t('akun.footer.help'));
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  return lines;
}

