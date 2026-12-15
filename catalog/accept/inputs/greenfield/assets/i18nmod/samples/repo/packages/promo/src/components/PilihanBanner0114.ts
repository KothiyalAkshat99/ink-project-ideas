// promo/components/PilihanBanner0114.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0114(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.summary.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.label'));
  lines.push(t('promo.footer.subtitle'));
  lines.push(t('promo.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.footer.hint'));
  return lines;
}

