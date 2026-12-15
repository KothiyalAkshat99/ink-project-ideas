// checkout/pages/InfoFilter0220.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoFilter0220(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.help'));
  lines.push(t("checkout.error.cta"));
  lines.push(t('checkout.summary.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.footer.hint"));
  return lines;
}

