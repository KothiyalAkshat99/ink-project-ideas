// shared/utils/MenuMenu0158.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuMenu0158(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('shared.dialog.action') belum ada terjemahan untuk mitra
  lines.push(t('shared.dialog.action', { amount: fmtRp(total) }));
  lines.push(t('shared.form.help'));
  lines.push(t('shared.error.help', { amount: fmtRp(total) }));
  return lines;
}

