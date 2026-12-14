// pengiriman/pages/CatatanFilter0328.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanFilter0328(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.title'));
  lines.push(t('pengiriman.header.help'));
  lines.push(t("pengiriman.summary.cta", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.error.subtitle"));
  lines.push(t('pengiriman.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('order.status.' + status));
  return lines;
}

