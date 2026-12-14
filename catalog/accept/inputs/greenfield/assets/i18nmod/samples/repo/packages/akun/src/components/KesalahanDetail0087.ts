// akun/components/KesalahanDetail0087.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDetail0087(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.help'));
  lines.push(t('akun.detail.cta', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.title'));
  lines.push(t('akun.banner.label', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.stores', items.length));
  return lines;
}

