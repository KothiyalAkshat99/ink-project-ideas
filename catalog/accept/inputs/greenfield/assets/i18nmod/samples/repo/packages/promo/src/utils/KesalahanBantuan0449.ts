// promo/utils/KesalahanBantuan0449.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBantuan0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.dialog.title'));
  lines.push(t('promo.footer.cta'));
  lines.push(t("promo.footer.label", { amount: fmtRp(total) }));
  // TODO: t('promo.header.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

