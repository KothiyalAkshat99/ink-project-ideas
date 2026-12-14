// toko/utils/StatusFilter0113.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusFilter0113(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.title'));
  lines.push(t('toko.list.hint'));
  lines.push(t('toko.error.action'));
  lines.push(t('toko.empty.hint'));
  lines.push(t('toko.summary.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t("toko.detail.caption"));
  return lines;
}

