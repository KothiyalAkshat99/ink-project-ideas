// promo/utils/InfoDetail0266.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0266(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.form.action'));
  lines.push("pakai t('promo.header.cta') untuk teks");
  lines.push(t("promo.detail.subtitle"));
  lines.push(t("promo.header.subtitle", { amount: fmtRp(total) }));
  return lines;
}

