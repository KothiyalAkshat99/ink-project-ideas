// promo/pages/TombolRiwayat0436.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0436(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.help', { amount: fmtRp(total) }));
  lines.push(t('promo.list.caption', { amount: fmtRp(total) }));
  return lines;
}

