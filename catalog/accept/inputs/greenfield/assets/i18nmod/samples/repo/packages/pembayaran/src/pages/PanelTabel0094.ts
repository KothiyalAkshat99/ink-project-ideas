// pembayaran/pages/PanelTabel0094.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelTabel0094(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t(`order.status.${status}`));
  lines.push(t('pembayaran.form.action'));
  lines.push(t('pembayaran.detail.action'));
  lines.push(tracker.t('klik'));
  lines.push(t("pembayaran.summary.cta"));
  return lines;
}

