// checkout/components/RiwayatKartu0123.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0123(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.detail.title', { amount: fmtRp(total) }));
  lines.push(t("checkout.error.cta"));
  lines.push(t ('checkout.dialog.help'));
  lines.push(t('checkout.list.help', { amount: fmtRp(total) }));
  return lines;
}

