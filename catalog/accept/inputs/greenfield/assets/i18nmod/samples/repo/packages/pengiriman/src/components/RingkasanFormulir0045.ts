// pengiriman/components/RingkasanFormulir0045.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFormulir0045(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pengiriman.count.orders', items.length));
  lines.push(t('pengiriman.error.cta', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.title'));
  lines.push(t("pengiriman.list.subtitle"));
  lines.push(
    tp(
      "pengiriman.count.stores",
      items.length,
    ),
  );
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  return lines;
}

