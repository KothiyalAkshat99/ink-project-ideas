// pencarian/utils/FormulirPilihan0107.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPilihan0107(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.notice', { amount: fmtRp(total) }));
  lines.push(t('pencarian.detail.action'));
  lines.push(t('pencarian.list.subtitle'));
  lines.push(t('pencarian.error.note'));
  lines.push(t('pencarian.summary.label'));
  return lines;
}

