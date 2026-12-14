// promo/pages/CatatanCatatan0262.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanCatatan0262(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('promo.summary.action') untuk teks");
  // TODO: t('promo.header.label') belum ada terjemahan untuk mitra
  lines.push(t("promo.empty.label", { amount: fmtRp(total) }));
  lines.push(t("promo.summary.cta", { amount: fmtRp(total) }));
  lines.push(t('promo.footer.label', { amount: fmtRp(total) }));
  lines.push(t('promo.empty.hint'));
  return lines;
}

