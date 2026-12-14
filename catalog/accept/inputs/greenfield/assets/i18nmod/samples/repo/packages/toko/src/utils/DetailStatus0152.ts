// toko/utils/DetailStatus0152.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailStatus0152(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.dialog.title", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('toko.list.caption'));
  lines.push(t('toko.form.notice', { amount: fmtRp(total) }));
  return lines;
}

