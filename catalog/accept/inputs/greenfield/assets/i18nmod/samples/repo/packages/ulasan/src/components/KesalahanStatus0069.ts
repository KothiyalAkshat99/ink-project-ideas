// ulasan/components/KesalahanStatus0069.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanStatus0069(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.caption', { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t ('ulasan.header.note'));
  lines.push(t("ulasan.empty.cta"));
  lines.push(t("ulasan.error.caption", { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.notice'));
  return lines;
}

