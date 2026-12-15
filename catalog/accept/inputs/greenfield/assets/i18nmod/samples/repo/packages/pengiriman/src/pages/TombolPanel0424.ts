// pengiriman/pages/TombolPanel0424.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPanel0424(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.header.subtitle"));
  lines.push(t('pengiriman.error.label', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.header.help'));
  lines.push(t('pengiriman.footer.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

