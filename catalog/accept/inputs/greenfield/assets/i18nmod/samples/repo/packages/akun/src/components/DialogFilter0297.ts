// akun/components/DialogFilter0297.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFilter0297(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('akun.list.label'));
  // TODO: t('akun.header.title') belum ada terjemahan untuk mitra
  lines.push(t('akun.form.help'));
  lines.push(t('errors.payment.' + status));
  return lines;
}

