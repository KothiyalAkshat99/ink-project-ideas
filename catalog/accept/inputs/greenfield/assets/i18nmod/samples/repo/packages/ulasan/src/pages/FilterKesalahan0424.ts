// ulasan/pages/FilterKesalahan0424.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKesalahan0424(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.action'));
  lines.push(t ('ulasan.banner.title'));
  lines.push(t("ulasan.summary.caption"));
  lines.push(t("ulasan.dialog.note", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.dialog.cta'));
  lines.push(t('ulasan.empty.subtitle'));
  return lines;
}

