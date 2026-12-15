// toko/components/FilterStatus0045.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterStatus0045(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t("toko.dialog.help", { amount: fmtRp(total) }));
  lines.push(t('toko.detail.cta', { amount: fmtRp(total) }));
  lines.push(t(`order.status.${status}`));
  return lines;
}

