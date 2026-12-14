// checkout/components/BantuanKosong0132.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKosong0132(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.detail.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.banner.hint', { amount: fmtRp(total) }));
  lines.push(t("checkout.error.title", { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.cta'));
  lines.push(t('checkout.banner.notice'));
  lines.push(t('checkout.empty.cta', { amount: fmtRp(total) }));
  return lines;
}

