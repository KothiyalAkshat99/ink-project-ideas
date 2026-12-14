// promo/pages/InfoInfo0328.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0328(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.error.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.summary.note') untuk teks");
  lines.push(t("promo.form.action", { amount: fmtRp(total) }));
  lines.push(t("promo.banner.subtitle"));
  return lines;
}

