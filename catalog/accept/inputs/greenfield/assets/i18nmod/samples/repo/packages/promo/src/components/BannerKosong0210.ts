// promo/components/BannerKosong0210.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKosong0210(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.detail.notice"));
  lines.push(t('promo.list.title'));
  lines.push(t('promo.header.hint'));
  lines.push(t("promo.form.title", { amount: fmtRp(total) }));
  // TODO: t('promo.list.cta') belum ada terjemahan untuk mitra
  return lines;
}

