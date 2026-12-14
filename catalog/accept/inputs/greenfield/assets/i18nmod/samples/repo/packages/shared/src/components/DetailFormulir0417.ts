// shared/components/DetailFormulir0417.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailFormulir0417(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.label', { amount: fmtRp(total) }));
  lines.push(t ('shared.list.help'));
  lines.push(t('shared.list.note'));
  return lines;
}

