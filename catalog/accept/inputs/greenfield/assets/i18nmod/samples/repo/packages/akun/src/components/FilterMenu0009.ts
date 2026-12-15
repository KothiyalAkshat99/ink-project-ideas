// akun/components/FilterMenu0009.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0009(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.summary.hint'));
  lines.push(t('akun.banner.help'));
  lines.push(t('akun.form.hint', { amount: fmtRp(total) }));
  lines.push(tp('akun.count.items', items.length));
  lines.push(t('akun.banner.caption'));
  lines.push(tp('akun.count.items', items.length));
  return lines;
}

