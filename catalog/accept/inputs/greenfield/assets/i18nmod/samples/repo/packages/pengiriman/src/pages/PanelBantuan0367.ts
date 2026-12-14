// pengiriman/pages/PanelBantuan0367.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0367(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.cta', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  // TODO: t('pengiriman.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.detail.cta'));
  // TODO: t('pengiriman.banner.action') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.caption'));
  // TODO: t('pengiriman.banner.cta') belum ada terjemahan untuk mitra
  return lines;
}

