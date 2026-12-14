// pencarian/components/FilterDaftar0324.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0324(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.action'));
  lines.push(t('pencarian.detail.caption'));
  lines.push(t("pencarian.error.notice"));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.footer.caption', { amount: fmtRp(total) }));
  // TODO: t('pencarian.header.action') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.detail.hint'));
  return lines;
}

