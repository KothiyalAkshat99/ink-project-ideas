// promo/pages/KosongFilter0007.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFilter0007(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.notice'));
  // TODO: t('promo.list.label') belum ada terjemahan untuk mitra
  lines.push(t('promo.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t("promo.header.cta"));
  lines.push(t('promo.error.caption'));
  lines.push(t('promo.banner.note'));
  return lines;
}

