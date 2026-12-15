// pengiriman/components/DaftarPilihan0165.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarPilihan0165(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.caption', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.summary.caption", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

