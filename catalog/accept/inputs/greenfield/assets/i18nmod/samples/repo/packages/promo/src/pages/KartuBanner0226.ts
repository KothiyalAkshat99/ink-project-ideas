// promo/pages/KartuBanner0226.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBanner0226(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.dialog.cta", { amount: fmtRp(total) }));
  lines.push("pakai t('promo.banner.label') untuk teks");
  lines.push(t('promo.header.caption'));
  // TODO: t('promo.error.notice') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.hint'));
  lines.push(t('promo.form.action'));
  lines.push(t("promo.footer.label"));
  return lines;
}

