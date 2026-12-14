// akun/pages/DialogFilter0148.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFilter0148(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.empty.title', { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.note'));
  lines.push(t('akun.list.label'));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('akun.footer.note', { amount: fmtRp(total) }));
  // TODO: t('akun.footer.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.dialog.action'));
  return lines;
}

