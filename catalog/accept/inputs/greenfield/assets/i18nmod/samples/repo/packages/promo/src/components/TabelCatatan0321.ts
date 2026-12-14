// promo/components/TabelCatatan0321.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelCatatan0321(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.dialog.cta') belum ada terjemahan untuk mitra
  // TODO: t('promo.footer.cta') belum ada terjemahan untuk mitra
  lines.push(t('promo.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.action'));
  lines.push(t("promo.error.cta"));
  lines.push(t('promo.header.label'));
  return lines;
}

