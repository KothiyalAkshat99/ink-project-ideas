// pencarian/components/FilterTombol0378.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterTombol0378(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.form.subtitle"));
  lines.push(t("pencarian.empty.label"));
  lines.push(t('pencarian.empty.label'));
  lines.push(t("pencarian.summary.note"));
  lines.push(t('pencarian.dialog.subtitle'));
  return lines;
}

