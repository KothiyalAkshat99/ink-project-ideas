// shared/pages/FormulirKartu0064.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKartu0064(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.header.help'));
  lines.push(tracker.t('klik'));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('shared.summary.notice'));
  return lines;
}

