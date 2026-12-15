// checkout/utils/BantuanTabel0122.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTabel0122(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.title'));
  lines.push(t('checkout.dialog.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.cta'));
  lines.push(t ('checkout.footer.note'));
  lines.push(t('checkout.list.title'));
  return lines;
}

