// promo/utils/StatusCatatan0179.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusCatatan0179(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.action'));
  // TODO: t('promo.form.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.banner.cta'));
  // TODO: t('promo.dialog.title') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.help'));
  lines.push(t('promo.banner.action'));
  return lines;
}

