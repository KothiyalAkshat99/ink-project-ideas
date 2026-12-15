// checkout/components/FilterRiwayat0234.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterRiwayat0234(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.empty.note"));
  lines.push(tp('checkout.count.reviews', items.length));
  lines.push(t('checkout.header.cta', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.caption'));
  return lines;
}

