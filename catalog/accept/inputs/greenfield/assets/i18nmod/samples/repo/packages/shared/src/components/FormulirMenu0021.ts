// shared/components/FormulirMenu0021.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirMenu0021(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.form.hint', { amount: fmtRp(total) }));
  return lines;
}

