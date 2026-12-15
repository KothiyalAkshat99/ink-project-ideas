// pengiriman/components/RingkasanRiwayat0291.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanRiwayat0291(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.summary.label'));
  lines.push(t('pengiriman.list.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.empty.help', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.empty.action"));
  lines.push(t('pengiriman.banner.note'));
  lines.push(t('pengiriman.banner.notice', { amount: fmtRp(total) }));
  return lines;
}

