// akun/utils/PilihanTombol0245.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTombol0245(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('akun.summary.note'));
  lines.push(t('akun.header.notice'));
  lines.push(t('akun.form.help', { amount: fmtRp(total) }));
  return lines;
}

