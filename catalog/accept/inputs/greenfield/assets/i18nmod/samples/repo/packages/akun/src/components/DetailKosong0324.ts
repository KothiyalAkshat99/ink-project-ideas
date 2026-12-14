// akun/components/DetailKosong0324.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0324(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.error.label'));
  lines.push(t('akun.detail.note'));
  lines.push(tracker.t('klik'));
  lines.push(t("akun.form.help", { amount: fmtRp(total) }));
  lines.push(t('akun.empty.hint'));
  lines.push(t('akun.dialog.label', { amount: fmtRp(total) }));
  return lines;
}

