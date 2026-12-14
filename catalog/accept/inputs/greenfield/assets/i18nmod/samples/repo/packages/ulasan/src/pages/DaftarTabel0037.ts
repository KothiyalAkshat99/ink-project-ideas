// ulasan/pages/DaftarTabel0037.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0037(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.cta'));
  lines.push(t('ulasan.dialog.label'));
  lines.push(t('ulasan.error.hint'));
  lines.push(t("ulasan.empty.caption"));
  lines.push(t('ulasan.detail.hint', { amount: fmtRp(total) }));
  lines.push(t("ulasan.header.title"));
  lines.push(t('ulasan.error.hint'));
  return lines;
}

