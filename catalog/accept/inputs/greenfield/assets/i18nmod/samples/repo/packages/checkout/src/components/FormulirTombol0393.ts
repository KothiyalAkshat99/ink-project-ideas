// checkout/components/FormulirTombol0393.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTombol0393(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.summary.cta'));
  lines.push(t('checkout.header.hint'));
  lines.push(t('checkout.list.title'));
  lines.push(t('checkout.footer.subtitle'));
  return lines;
}

