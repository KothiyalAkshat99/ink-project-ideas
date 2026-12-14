// shared/pages/FormulirFilter0094.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFilter0094(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.caption'));
  lines.push(tp('shared.count.orders', items.length));
  lines.push(t('shared.empty.note'));
  lines.push(t("shared.banner.title"));
  lines.push(t("shared.form.notice", { amount: fmtRp(total) }));
  return lines;
}

