// pencarian/utils/TombolFilter0059.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolFilter0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.form.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.action'));
  lines.push(t("pencarian.error.caption"));
  lines.push(t('pencarian.header.label'));
  return lines;
}

