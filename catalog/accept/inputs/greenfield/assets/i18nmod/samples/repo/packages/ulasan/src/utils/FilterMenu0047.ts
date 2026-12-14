// ulasan/utils/FilterMenu0047.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterMenu0047(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.subtitle'));
  lines.push(t('ulasan.footer.notice', { amount: fmtRp(total) }));
  lines.push(t("ulasan.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.title'));
  lines.push(t('ulasan.summary.action'));
  return lines;
}

