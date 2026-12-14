// promo/components/KartuDaftar0000.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDaftar0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('promo.detail.caption'));
  lines.push(t ('promo.detail.cta'));
  lines.push(t("promo.list.hint"));
  lines.push(t('promo.list.action', { amount: fmtRp(total) }));
  lines.push(t("promo.error.label", { amount: fmtRp(total) }));
  // TODO: t('promo.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('promo.summary.label'));
  return lines;
}

