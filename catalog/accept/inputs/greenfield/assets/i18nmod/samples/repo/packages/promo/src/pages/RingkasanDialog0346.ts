// promo/pages/RingkasanDialog0346.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDialog0346(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.empty.cta'));
  lines.push(t('promo.header.title', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.cta'));
  lines.push(t('promo.footer.cta'));
  return lines;
}

