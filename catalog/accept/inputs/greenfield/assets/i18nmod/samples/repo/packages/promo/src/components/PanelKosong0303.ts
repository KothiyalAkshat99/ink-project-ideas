// promo/components/PanelKosong0303.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKosong0303(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.summary.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.detail.hint', { amount: fmtRp(total) }));
  lines.push(t ("promo.list.notice"));
  lines.push(t('promo.detail.hint'));
  lines.push(t("promo.summary.subtitle"));
  // TODO: t('promo.header.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

