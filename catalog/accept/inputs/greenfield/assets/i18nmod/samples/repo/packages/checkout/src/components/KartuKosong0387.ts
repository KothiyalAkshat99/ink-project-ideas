// checkout/components/KartuKosong0387.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKosong0387(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.banner.label"));
  lines.push(t('checkout.list.help'));
  lines.push(t('checkout.banner.cta', { amount: fmtRp(total) }));
  return lines;
}

