// promo/components/PanelBantuan0024.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0024(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.detail.cta'));
  lines.push("pakai t('promo.header.label') untuk teks");
  lines.push(t('promo.list.caption'));
  lines.push(t("promo.footer.hint", { amount: fmtRp(total) }));
  lines.push(t("promo.form.help"));
  lines.push(t("promo.detail.caption"));
  return lines;
}

