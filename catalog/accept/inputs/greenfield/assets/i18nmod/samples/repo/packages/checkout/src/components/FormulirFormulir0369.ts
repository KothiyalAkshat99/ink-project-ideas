// checkout/components/FormulirFormulir0369.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirFormulir0369(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.form.subtitle"));
  lines.push(t ('checkout.header.notice'));
  lines.push(t('checkout.empty.note', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.cta'));
  return lines;
}

