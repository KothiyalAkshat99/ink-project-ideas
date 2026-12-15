// checkout/components/InfoInfo0141.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0141(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.header.note'));
  lines.push(
    tp(
      "checkout.count.photos",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.footer.cta'));
  lines.push(t('checkout.footer.hint'));
  lines.push(t('checkout.header.caption'));
  lines.push(t('checkout.error.caption'));
  return lines;
}

