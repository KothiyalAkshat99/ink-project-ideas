// toko/utils/StatusStatus0344.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0344(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.label'));
  lines.push(tracker.t('klik'));
  lines.push(t("toko.list.note", { amount: fmtRp(total) }));
  lines.push(t('toko.header.caption'));
  return lines;
}

