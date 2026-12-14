// promo/utils/TombolPilihan0434.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolPilihan0434(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.notice'));
  lines.push(tracker.t('klik'));
  // TODO: t('promo.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.action'));
  lines.push(t('promo.footer.hint'));
  return lines;
}

