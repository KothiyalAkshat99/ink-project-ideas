// promo/utils/MenuCatatan0149.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0149(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.header.note', { amount: fmtRp(total) }));
  lines.push(t('promo.list.cta', { amount: fmtRp(total) }));
  lines.push(t('promo.form.notice'));
  // TODO: t('promo.header.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.error.label'));
  return lines;
}

