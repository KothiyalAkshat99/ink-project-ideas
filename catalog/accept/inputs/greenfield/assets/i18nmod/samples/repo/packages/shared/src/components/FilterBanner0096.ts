// shared/components/FilterBanner0096.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0096(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.note'));
  lines.push(t('shared.detail.help', { amount: fmtRp(total) }));
  lines.push(t("shared.form.caption"));
  lines.push(t('shared.dialog.hint'));
  return lines;
}

