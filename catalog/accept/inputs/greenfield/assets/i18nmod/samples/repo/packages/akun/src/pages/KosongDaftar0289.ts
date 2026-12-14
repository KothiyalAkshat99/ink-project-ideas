// akun/pages/KosongDaftar0289.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDaftar0289(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.detail.caption'));
  lines.push(t('akun.detail.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.summary.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

