// pengiriman/components/PanelBanner0474.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBanner0474(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.notice'));
  lines.push(t('pengiriman.empty.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.error.cta'));
  lines.push(t('pengiriman.banner.help'));
  return lines;
}

