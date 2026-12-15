// promo/pages/TabelBanner0040.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBanner0040(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.hint', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.cta'));
  lines.push(t('promo.dialog.label', { amount: fmtRp(total) }));
  // TODO: t('promo.detail.label') belum ada terjemahan untuk mitra
  return lines;
}

