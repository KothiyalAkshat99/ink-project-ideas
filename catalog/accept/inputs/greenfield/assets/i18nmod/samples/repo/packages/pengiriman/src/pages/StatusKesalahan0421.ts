// pengiriman/pages/StatusKesalahan0421.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0421(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.detail.notice'));
  lines.push(t("pengiriman.error.caption"));
  lines.push(
    tp(
      'pengiriman.count.stores',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.header.notice'));
  return lines;
}

