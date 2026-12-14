// shared/utils/FormulirKesalahan0251.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKesalahan0251(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('shared.form.title', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.subtitle'));
  lines.push(t ('shared.empty.title'));
  lines.push(t ('shared.summary.action'));
  return lines;
}

