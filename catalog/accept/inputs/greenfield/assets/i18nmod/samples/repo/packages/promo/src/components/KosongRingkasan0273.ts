// promo/components/KosongRingkasan0273.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongRingkasan0273(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.notice'));
  lines.push(t('promo.banner.caption', { amount: fmtRp(total) }));
  lines.push(t("promo.error.hint"));
  lines.push(t('promo.dialog.notice', { amount: fmtRp(total) }));
  lines.push(t('promo.header.hint'));
  // TODO: t('promo.header.hint') belum ada terjemahan untuk mitra
  return lines;
}

