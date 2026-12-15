// shared/pages/FormulirBanner0343.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBanner0343(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.error.help'));
  lines.push(t("shared.empty.cta", { amount: fmtRp(total) }));
  lines.push(t ('shared.error.caption'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.empty.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('shared.summary.label'));
  return lines;
}

