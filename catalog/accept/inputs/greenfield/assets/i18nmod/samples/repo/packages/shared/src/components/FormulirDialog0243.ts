// shared/components/FormulirDialog0243.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDialog0243(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("shared.list.note"));
  lines.push(t ("shared.header.cta"));
  lines.push(t('shared.form.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.banner.label'));
  return lines;
}

