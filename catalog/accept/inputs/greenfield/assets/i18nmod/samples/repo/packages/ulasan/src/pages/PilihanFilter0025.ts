// ulasan/pages/PilihanFilter0025.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFilter0025(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.error.title"));
  lines.push(t ('ulasan.footer.help'));
  lines.push(t('ulasan.error.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.form.note'));
  lines.push(t('ulasan.form.cta'));
  lines.push(t('ulasan.list.caption'));
  return lines;
}

