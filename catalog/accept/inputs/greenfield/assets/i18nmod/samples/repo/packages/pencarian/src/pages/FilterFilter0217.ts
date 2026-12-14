// pencarian/pages/FilterFilter0217.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFilter0217(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.banner.notice"));
  // TODO: t('pencarian.form.caption') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.form.help', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(t('pencarian.header.caption', { amount: fmtRp(total) }));
  return lines;
}

