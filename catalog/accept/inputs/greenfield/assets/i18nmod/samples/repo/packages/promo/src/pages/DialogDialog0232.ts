// promo/pages/DialogDialog0232.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDialog0232(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("promo.error.action"));
  lines.push(t('promo.dialog.action'));
  lines.push(t('promo.error.action', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

