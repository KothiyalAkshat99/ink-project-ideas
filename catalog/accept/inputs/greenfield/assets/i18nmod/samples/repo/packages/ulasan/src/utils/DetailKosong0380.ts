// ulasan/utils/DetailKosong0380.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.notice', { amount: fmtRp(total) }));
  lines.push(tp('ulasan.count.stores', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t("ulasan.empty.caption"));
  // TODO: t('ulasan.detail.hint') belum ada terjemahan untuk mitra
  // TODO: t('ulasan.header.caption') belum ada terjemahan untuk mitra
  return lines;
}

