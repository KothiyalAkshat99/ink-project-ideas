// shared/components/FormulirTabel0018.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTabel0018(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.header.action"));
  lines.push(t('shared.summary.help'));
  lines.push(t("shared.summary.action", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

