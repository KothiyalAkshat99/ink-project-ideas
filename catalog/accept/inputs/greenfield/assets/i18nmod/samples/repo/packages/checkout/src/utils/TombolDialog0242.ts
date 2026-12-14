// checkout/utils/TombolDialog0242.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDialog0242(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.error.label'));
  lines.push(t('checkout.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.title', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      "checkout.count.photos",
      items.length,
    ),
  );
  return lines;
}

