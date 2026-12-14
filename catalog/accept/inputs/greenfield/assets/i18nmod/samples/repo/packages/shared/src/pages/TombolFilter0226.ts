// shared/pages/TombolFilter0226.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolFilter0226(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.form.note'));
  lines.push(t("shared.dialog.action", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("shared.list.caption"));
  lines.push(t('shared.summary.label'));
  lines.push(t('shared.error.note'));
  return lines;
}

