// promo/pages/DaftarTombol0046.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTombol0046(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.label', { amount: fmtRp(total) }));
  lines.push(t('promo.detail.cta'));
  lines.push(t('promo.error.notice'));
  return lines;
}

