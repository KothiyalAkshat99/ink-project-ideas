// akun/components/KesalahanKosong0357.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKosong0357(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('akun.detail.hint'));
  lines.push(tp('akun.count.items', items.length));
  lines.push(t('akun.form.caption'));
  // TODO: t('akun.header.label') belum ada terjemahan untuk mitra
  lines.push(t('akun.empty.title', { amount: fmtRp(total) }));
  lines.push(t('akun.list.action'));
  lines.push(t('akun.dialog.notice'));
  return lines;
}

