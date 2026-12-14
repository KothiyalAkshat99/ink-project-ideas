// promo/pages/BantuanCatatan0373.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanCatatan0373(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.header.caption"));
  // TODO: t('promo.error.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.dialog.hint'));
  lines.push(t('promo.empty.caption', { amount: fmtRp(total) }));
  return lines;
}

