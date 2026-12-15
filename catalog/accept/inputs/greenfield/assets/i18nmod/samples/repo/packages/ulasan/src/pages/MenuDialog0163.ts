// ulasan/pages/MenuDialog0163.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDialog0163(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.form.help'));
  lines.push(t("ulasan.dialog.cta", { amount: fmtRp(total) }));
  lines.push(t("ulasan.form.cta"));
  lines.push(tracker.t('klik'));
  // TODO: t('ulasan.form.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('ulasan.detail.hint'));
  return lines;
}

