// pengiriman/utils/PanelMenu0134.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelMenu0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.summary.action'));
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(t('pengiriman.empty.hint'));
  lines.push(t('pengiriman.footer.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.cta'));
  return lines;
}

