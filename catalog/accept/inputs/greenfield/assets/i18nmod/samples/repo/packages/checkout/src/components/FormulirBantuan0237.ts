// checkout/components/FormulirBantuan0237.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBantuan0237(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.empty.label", { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.list.subtitle') untuk teks");
  lines.push(t('checkout.detail.note'));
  return lines;
}

