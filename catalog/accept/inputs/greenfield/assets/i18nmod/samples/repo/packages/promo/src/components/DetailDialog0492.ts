// promo/components/DetailDialog0492.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDialog0492(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.action'));
  lines.push(t('promo.form.cta'));
  // TODO: t('promo.list.cta') belum ada terjemahan untuk mitra
  lines.push(t("promo.dialog.caption", { amount: fmtRp(total) }));
  lines.push(t('promo.summary.help'));
  // TODO: t('promo.list.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.caption'));
  return lines;
}

