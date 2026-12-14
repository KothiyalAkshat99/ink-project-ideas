// ulasan/components/KesalahanKartu0342.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKartu0342(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.dialog.label', { amount: fmtRp(total) }));
  lines.push(t("ulasan.footer.note"));
  lines.push(t('ulasan.detail.hint'));
  lines.push(t('ulasan.form.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

