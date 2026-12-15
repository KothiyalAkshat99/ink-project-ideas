// checkout/utils/TombolKosong0449.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKosong0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.empty.help"));
  lines.push(t('checkout.form.action'));
  return lines;
}

