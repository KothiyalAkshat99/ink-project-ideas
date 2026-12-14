// promo/components/DaftarFilter0354.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarFilter0354(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.title'));
  lines.push(t('promo.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.caption', { amount: fmtRp(total) }));
  return lines;
}

