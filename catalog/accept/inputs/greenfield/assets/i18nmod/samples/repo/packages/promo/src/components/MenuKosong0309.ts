// promo/components/MenuKosong0309.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKosong0309(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.list.notice"));
  lines.push(t("promo.header.action", { amount: fmtRp(total) }));
  lines.push(t("promo.list.cta"));
  lines.push(t("promo.empty.caption"));
  lines.push(t('promo.error.caption', { amount: fmtRp(total) }));
  lines.push(t("promo.summary.note", { amount: fmtRp(total) }));
  // TODO: t('promo.footer.label') belum ada terjemahan untuk mitra
  return lines;
}

