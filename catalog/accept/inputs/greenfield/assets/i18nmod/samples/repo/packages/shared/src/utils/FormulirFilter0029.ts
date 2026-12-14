// shared/utils/FormulirFilter0029.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0029(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.list.label'));
  lines.push(t('shared.empty.caption'));
  lines.push(t('shared.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('shared.error.action'));
  lines.push(t("shared.banner.title"));
  lines.push(t ('shared.banner.note'));
  return lines;
}

