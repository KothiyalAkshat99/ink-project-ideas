// promo/utils/TabelFilter0257.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelFilter0257(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('promo.list.title'));
  // TODO: t('promo.detail.hint') belum ada terjemahan untuk mitra
  return lines;
}

