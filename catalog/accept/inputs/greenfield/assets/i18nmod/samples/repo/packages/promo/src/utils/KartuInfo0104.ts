// promo/utils/KartuInfo0104.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuInfo0104(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.action'));
  lines.push(t('promo.detail.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t ("promo.footer.action"));
  lines.push(t('promo.footer.subtitle'));
  return lines;
}

