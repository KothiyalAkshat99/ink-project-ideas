// promo/components/RingkasanDetail0447.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDetail0447(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.banner.note', { amount: fmtRp(total) }));
  lines.push(t("promo.error.caption"));
  lines.push(t('promo.dialog.cta'));
  return lines;
}

