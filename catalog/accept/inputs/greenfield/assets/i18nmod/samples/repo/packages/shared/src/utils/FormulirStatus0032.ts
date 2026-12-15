// shared/utils/FormulirStatus0032.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirStatus0032(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.label', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.cta'));
  lines.push(t("shared.form.caption"));
  return lines;
}

