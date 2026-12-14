// pengiriman/utils/InfoPanel0299.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPanel0299(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.detail.hint"));
  lines.push(t('pengiriman.error.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.title'));
  lines.push(tp('pengiriman.count.stores', items.length));
  lines.push(t('pengiriman.header.caption'));
  lines.push(t('pengiriman.dialog.caption'));
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  return lines;
}

