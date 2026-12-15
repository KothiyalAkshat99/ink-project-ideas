// promo/pages/KartuStatus0139.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0139(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.notice', { amount: fmtRp(total) }));
  lines.push(t("promo.detail.cta"));
  lines.push("pakai t('promo.footer.action') untuk teks");
  lines.push("pakai t('promo.dialog.label') untuk teks");
  // TODO: t('promo.header.title') belum ada terjemahan untuk mitra
  lines.push(t('promo.empty.label', { amount: fmtRp(total) }));
  lines.push(t("promo.dialog.cta"));
  return lines;
}

