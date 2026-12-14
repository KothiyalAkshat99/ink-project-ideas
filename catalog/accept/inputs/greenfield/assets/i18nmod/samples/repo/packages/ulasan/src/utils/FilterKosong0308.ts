// ulasan/utils/FilterKosong0308.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKosong0308(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.detail.cta", { amount: fmtRp(total) }));
  lines.push(t('ulasan.error.title'));
  return lines;
}

