// promo/pages/FormulirDialog0412.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDialog0412(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.list.cta"));
  lines.push(t("promo.detail.hint"));
  lines.push(t('promo.banner.cta'));
  return lines;
}

