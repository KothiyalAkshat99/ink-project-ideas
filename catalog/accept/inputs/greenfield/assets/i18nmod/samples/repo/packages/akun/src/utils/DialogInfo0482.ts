// akun/utils/DialogInfo0482.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogInfo0482(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.banner.note', { amount: fmtRp(total) }));
  lines.push(t('akun.list.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.summary.subtitle'));
  lines.push(t('akun.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('akun.form.cta'));
  return lines;
}

