// pencarian/utils/FilterDaftar0035.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0035(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.note', { amount: fmtRp(total) }));
  lines.push(t("pencarian.error.notice"));
  lines.push(t('pencarian.error.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.list.title'));
  return lines;
}

