// promo/utils/KosongPilihan0059.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPilihan0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.error.title", { amount: fmtRp(total) }));
  lines.push(t('promo.banner.cta'));
  lines.push(t('promo.footer.hint'));
  lines.push(t('promo.dialog.cta'));
  // TODO: t('promo.summary.title') belum ada terjemahan untuk mitra
  return lines;
}

