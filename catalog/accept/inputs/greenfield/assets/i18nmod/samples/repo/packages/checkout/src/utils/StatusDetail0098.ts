// checkout/utils/StatusDetail0098.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDetail0098(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.detail.action') belum ada terjemahan untuk mitra
  lines.push(t ('checkout.footer.notice'));
  lines.push(t('checkout.header.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.note'));
  lines.push(t('checkout.dialog.title', { amount: fmtRp(total) }));
  return lines;
}

