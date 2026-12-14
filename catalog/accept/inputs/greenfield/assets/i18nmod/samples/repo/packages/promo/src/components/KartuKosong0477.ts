// promo/components/KartuKosong0477.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0477(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.error.note", { amount: fmtRp(total) }));
  lines.push(t('promo.header.note', { amount: fmtRp(total) }));
  // TODO: t('promo.footer.action') belum ada terjemahan untuk mitra
  lines.push(t("promo.detail.action"));
  // TODO: t('promo.dialog.cta') belum ada terjemahan untuk mitra
  return lines;
}

