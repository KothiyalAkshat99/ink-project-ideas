// promo/utils/StatusPanel0467.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0467(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.footer.cta", { amount: fmtRp(total) }));
  // TODO: t('promo.empty.label') belum ada terjemahan untuk mitra
  lines.push(t("promo.summary.notice", { amount: fmtRp(total) }));
  return lines;
}

