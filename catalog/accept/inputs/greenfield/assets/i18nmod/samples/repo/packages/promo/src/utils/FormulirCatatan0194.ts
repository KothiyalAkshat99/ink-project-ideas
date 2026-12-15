// promo/utils/FormulirCatatan0194.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0194(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.header.action", { amount: fmtRp(total) }));
  lines.push(t('promo.banner.notice'));
  // TODO: t('promo.error.label') belum ada terjemahan untuk mitra
  // TODO: t('promo.list.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.subtitle'));
  return lines;
}

