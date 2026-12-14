// cart/pages/InfoFormulir0382.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFormulir0382(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.header.title', { amount: fmtRp(total) }));
  lines.push(t("cart.empty.hint", { amount: fmtRp(total) }));
  return lines;
}

