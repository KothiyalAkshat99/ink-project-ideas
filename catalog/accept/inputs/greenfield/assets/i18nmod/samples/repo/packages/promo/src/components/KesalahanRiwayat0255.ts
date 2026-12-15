// promo/components/KesalahanRiwayat0255.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanRiwayat0255(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.detail.caption') belum ada terjemahan untuk mitra
  lines.push(t("promo.header.title"));
  lines.push(t('promo.dialog.label', { amount: fmtRp(total) }));
  lines.push(t('promo.error.help', { amount: fmtRp(total) }));
  lines.push(t("promo.header.cta"));
  lines.push(t('promo.list.label'));
  lines.push(t('promo.dialog.cta', { amount: fmtRp(total) }));
  return lines;
}

