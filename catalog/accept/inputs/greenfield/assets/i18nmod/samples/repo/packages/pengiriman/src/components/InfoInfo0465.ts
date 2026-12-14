// pengiriman/components/InfoInfo0465.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0465(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.detail.help", { amount: fmtRp(total) }));
  lines.push(t("pengiriman.summary.title"));
  lines.push(
    tp(
      'pengiriman.count.reviews',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

