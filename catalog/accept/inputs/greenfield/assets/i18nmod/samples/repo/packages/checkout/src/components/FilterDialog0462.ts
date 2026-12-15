// checkout/components/FilterDialog0462.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDialog0462(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.label'));
  lines.push(t("checkout.error.help"));
  // TODO: t('checkout.form.help') belum ada terjemahan untuk mitra
  return lines;
}

