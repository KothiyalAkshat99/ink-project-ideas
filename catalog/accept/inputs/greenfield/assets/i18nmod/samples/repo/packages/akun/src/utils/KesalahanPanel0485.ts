// akun/utils/KesalahanPanel0485.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanPanel0485(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.hint'));
  lines.push(t('akun.form.note'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.summary.label'));
  lines.push(t('akun.dialog.action', { amount: fmtRp(total) }));
  return lines;
}

