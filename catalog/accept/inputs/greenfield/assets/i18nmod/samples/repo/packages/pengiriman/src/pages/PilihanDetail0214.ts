// pengiriman/pages/PilihanDetail0214.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0214(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.header.label', { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.banner.hint'));
  lines.push(t("pengiriman.header.title"));
  lines.push(t("pengiriman.detail.note"));
  lines.push(tp("pengiriman.count.reviews", items.length));
  return lines;
}

