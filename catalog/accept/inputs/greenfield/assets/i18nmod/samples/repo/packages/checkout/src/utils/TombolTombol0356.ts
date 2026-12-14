// checkout/utils/TombolTombol0356.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolTombol0356(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.hint'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      "checkout.count.photos",
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.title'));
  lines.push(t('checkout.list.cta'));
  return lines;
}

