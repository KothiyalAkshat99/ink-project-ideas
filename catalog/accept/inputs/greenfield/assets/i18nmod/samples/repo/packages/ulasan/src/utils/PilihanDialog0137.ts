// ulasan/utils/PilihanDialog0137.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDialog0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.form.caption"));
  lines.push(t('ulasan.empty.note'));
  lines.push(t ('ulasan.list.cta'));
  lines.push(t('ulasan.detail.action'));
  lines.push(t('ulasan.error.cta', { amount: fmtRp(total) }));
  return lines;
}

