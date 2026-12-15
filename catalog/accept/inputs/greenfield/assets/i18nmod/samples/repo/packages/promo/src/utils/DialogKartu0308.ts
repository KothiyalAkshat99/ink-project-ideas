// promo/utils/DialogKartu0308.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKartu0308(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.cta'));
  lines.push(t('promo.footer.cta'));
  lines.push(t("promo.summary.hint", { amount: fmtRp(total) }));
  lines.push(t("promo.footer.help"));
  lines.push(tracker.t('klik'));
  return lines;
}

