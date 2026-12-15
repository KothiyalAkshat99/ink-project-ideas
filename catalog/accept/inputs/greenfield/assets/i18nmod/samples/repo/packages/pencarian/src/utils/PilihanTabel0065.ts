// pencarian/utils/PilihanTabel0065.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanTabel0065(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.stores', items.length));
  lines.push(t ('pencarian.header.label'));
  lines.push(t("pencarian.dialog.notice", { amount: fmtRp(total) }));
  // TODO: t('pencarian.header.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  // TODO: t('pencarian.error.notice') belum ada terjemahan untuk mitra
  // TODO: t('pencarian.detail.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

