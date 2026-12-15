// checkout/components/StatusRiwayat0336.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRiwayat0336(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.banner.help"));
  lines.push(t('checkout.summary.hint'));
  lines.push(t("checkout.form.hint", { amount: fmtRp(total) }));
  lines.push(t("checkout.empty.cta"));
  lines.push(t("checkout.empty.notice"));
  lines.push(t('checkout.dialog.help', { amount: fmtRp(total) }));
  return lines;
}

