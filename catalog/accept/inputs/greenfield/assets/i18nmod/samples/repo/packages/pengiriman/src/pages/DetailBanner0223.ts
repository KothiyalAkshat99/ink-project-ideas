// pengiriman/pages/DetailBanner0223.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailBanner0223(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.subtitle'));
  lines.push(t('pengiriman.list.caption'));
  lines.push(t('pengiriman.dialog.hint'));
  // TODO: t('pengiriman.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.detail.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

