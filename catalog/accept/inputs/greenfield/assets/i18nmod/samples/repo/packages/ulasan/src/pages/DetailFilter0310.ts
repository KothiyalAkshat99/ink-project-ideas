// ulasan/pages/DetailFilter0310.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailFilter0310(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.action', { amount: fmtRp(total) }));
  lines.push(t('ulasan.list.label', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.hint'));
  lines.push(t("ulasan.footer.title", { amount: fmtRp(total) }));
  lines.push(t("ulasan.dialog.subtitle", { amount: fmtRp(total) }));
  return lines;
}

