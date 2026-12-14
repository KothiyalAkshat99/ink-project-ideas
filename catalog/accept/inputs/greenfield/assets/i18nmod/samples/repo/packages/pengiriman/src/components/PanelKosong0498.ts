// pengiriman/components/PanelKosong0498.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKosong0498(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.list.action'));
  lines.push(t('pengiriman.footer.title'));
  lines.push(t('pengiriman.summary.notice'));
  return lines;
}

