// promo/pages/DialogMenu0094.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogMenu0094(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('promo.form.note') belum ada terjemahan untuk mitra
  lines.push(t('promo.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('promo.summary.notice'));
  return lines;
}

