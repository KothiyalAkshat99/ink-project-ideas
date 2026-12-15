// akun/pages/DialogInfo0205.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogInfo0205(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.subtitle'));
  lines.push(t('akun.banner.notice'));
  lines.push(t ('akun.detail.help'));
  lines.push(t('akun.banner.help', { amount: fmtRp(total) }));
  lines.push(t('akun.summary.notice'));
  lines.push(tracker.t('klik'));
  return lines;
}

