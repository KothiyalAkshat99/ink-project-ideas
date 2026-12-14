// akun/pages/StatusStatus0007.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0007(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.list.action', { amount: fmtRp(total) }));
  lines.push(t('akun.form.note', { amount: fmtRp(total) }));
  lines.push(t("akun.footer.notice"));
  lines.push(t('akun.detail.hint', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.help'));
  // TODO: t('akun.empty.cta') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

