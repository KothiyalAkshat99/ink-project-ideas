// shared/components/StatusDialog0231.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDialog0231(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.error.subtitle'));
  lines.push(t('shared.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('shared.form.caption'));
  lines.push(t("shared.detail.help"));
  return lines;
}

