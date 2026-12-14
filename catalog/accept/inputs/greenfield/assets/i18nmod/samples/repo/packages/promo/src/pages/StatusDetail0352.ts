// promo/pages/StatusDetail0352.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0352(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.caption'));
  // TODO: t('promo.list.cta') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.cta'));
  lines.push(t('promo.footer.subtitle'));
  return lines;
}

