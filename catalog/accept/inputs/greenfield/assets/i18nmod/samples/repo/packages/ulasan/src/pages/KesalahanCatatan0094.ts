// ulasan/pages/KesalahanCatatan0094.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanCatatan0094(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.list.notice"));
  lines.push(t('ulasan.header.caption'));
  lines.push(t('ulasan.banner.action'));
  lines.push(t('shipping.courier.' + status));
  lines.push(t ('ulasan.error.hint'));
  return lines;
}

