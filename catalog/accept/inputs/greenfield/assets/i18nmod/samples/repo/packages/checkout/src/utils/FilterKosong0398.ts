// checkout/utils/FilterKosong0398.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKosong0398(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.hint'));
  lines.push(t('checkout.error.title'));
  lines.push(t("checkout.list.cta"));
  lines.push(t ('checkout.header.notice'));
  lines.push(t('checkout.banner.subtitle', { amount: fmtRp(total) }));
  return lines;
}

