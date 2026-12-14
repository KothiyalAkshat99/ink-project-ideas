// pengiriman/pages/KartuPanel0436.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPanel0436(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.empty.notice'));
  lines.push(
    tp(
      "pengiriman.count.orders",
      items.length,
    ),
  );
  lines.push(t('pengiriman.header.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.error.cta"));
  return lines;
}

