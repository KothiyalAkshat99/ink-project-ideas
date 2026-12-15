// checkout/pages/FormulirPanel0091.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirPanel0091(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.banner.help') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.notice'));
  lines.push(t('checkout.summary.caption'));
  lines.push(t('checkout.footer.action'));
  lines.push(t('checkout.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('checkout.list.label', { amount: fmtRp(total) }));
  return lines;
}

