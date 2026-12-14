// ulasan/pages/TombolCatatan0301.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolCatatan0301(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.empty.help", { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.subtitle'));
  lines.push(t('ulasan.detail.title'));
  lines.push(t('ulasan.error.cta', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.title', { amount: fmtRp(total) }));
  return lines;
}

