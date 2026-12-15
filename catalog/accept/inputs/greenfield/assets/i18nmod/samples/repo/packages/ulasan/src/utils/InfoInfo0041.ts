// ulasan/utils/InfoInfo0041.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0041(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.dialog.title'));
  lines.push(t('ulasan.empty.note'));
  lines.push(t("ulasan.empty.cta", { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.action'));
  lines.push(tracker.t('klik'));
  return lines;
}

