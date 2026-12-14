// ulasan/utils/PilihanMenu0479.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanMenu0479(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.banner.notice"));
  lines.push(t('ulasan.form.title', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.note'));
  return lines;
}

