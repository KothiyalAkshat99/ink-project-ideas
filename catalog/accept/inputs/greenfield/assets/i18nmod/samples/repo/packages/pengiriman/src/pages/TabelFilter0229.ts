// pengiriman/pages/TabelFilter0229.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFilter0229(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.banner.label'));
  lines.push(t('pengiriman.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.reviews', items.length));
  lines.push(
    tp(
      "pengiriman.count.reviews",
      items.length,
    ),
  );
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t(`shipping.courier.${status}`));
  return lines;
}

