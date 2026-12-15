// akun/pages/BannerDaftar0466.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerDaftar0466(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.action'));
  lines.push(t('akun.error.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t('akun.header.notice'));
  lines.push(t('akun.detail.action'));
  return lines;
}

