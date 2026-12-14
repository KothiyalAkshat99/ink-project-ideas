// akun/pages/FilterPilihan0223.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0223(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.notice'));
  lines.push(tp('akun.count.stores', items.length));
  lines.push(t('akun.summary.hint'));
  lines.push(t("akun.error.caption"));
  return lines;
}

