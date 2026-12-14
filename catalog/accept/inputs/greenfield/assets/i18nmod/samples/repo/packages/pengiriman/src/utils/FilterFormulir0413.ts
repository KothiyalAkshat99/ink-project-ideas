// pengiriman/utils/FilterFormulir0413.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0413(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.notice'));
  lines.push(t ('pengiriman.summary.caption'));
  lines.push(t("pengiriman.detail.notice"));
  lines.push(
    tp(
      'pengiriman.count.photos',
      items.length,
    ),
  );
  return lines;
}

