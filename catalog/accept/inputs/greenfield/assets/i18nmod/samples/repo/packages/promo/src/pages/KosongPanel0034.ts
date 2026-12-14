// promo/pages/KosongPanel0034.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0034(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.header.notice'));
  // TODO: t('promo.detail.help') belum ada terjemahan untuk mitra
  lines.push(t("promo.detail.note", { amount: fmtRp(total) }));
  lines.push(t('promo.header.subtitle'));
  // TODO: t('promo.form.help') belum ada terjemahan untuk mitra
  return lines;
}

