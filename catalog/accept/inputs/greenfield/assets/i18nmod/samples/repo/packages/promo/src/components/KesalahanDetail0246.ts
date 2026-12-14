// promo/components/KesalahanDetail0246.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDetail0246(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.notice'));
  lines.push(t('promo.summary.notice'));
  lines.push(t('promo.summary.action'));
  lines.push(t('promo.dialog.action'));
  lines.push(t('promo.list.title'));
  lines.push(t('promo.detail.note', { amount: fmtRp(total) }));
  // TODO: t('promo.detail.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

