// checkout/utils/InfoKosong0059.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKosong0059(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.form.subtitle', { amount: fmtRp(total) }));
  // TODO: t('checkout.footer.help') belum ada terjemahan untuk mitra
  return lines;
}

