// promo/components/FormulirMenu0183.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirMenu0183(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.action'));
  lines.push(t("promo.form.hint"));
  lines.push(t('promo.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('promo.header.hint'));
  return lines;
}

