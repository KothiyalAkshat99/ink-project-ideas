// akun/pages/KosongTabel0004.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongTabel0004(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('akun.list.label'));
  lines.push(t('akun.empty.label'));
  lines.push(tp('akun.count.photos', items.length));
  return lines;
}

