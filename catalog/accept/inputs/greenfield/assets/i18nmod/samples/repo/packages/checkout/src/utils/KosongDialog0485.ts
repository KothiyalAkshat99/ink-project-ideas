// checkout/utils/KosongDialog0485.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongDialog0485(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.hint'));
  lines.push(t('checkout.header.caption'));
  lines.push(t("checkout.detail.cta", { amount: fmtRp(total) }));
  return lines;
}

