// ulasan/pages/PanelMenu0112.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelMenu0112(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.list.title'));
  lines.push(t('ulasan.empty.note', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.form.title"));
  lines.push(t('ulasan.list.title'));
  lines.push(t('ulasan.dialog.subtitle'));
  lines.push(t("ulasan.summary.title"));
  return lines;
}

