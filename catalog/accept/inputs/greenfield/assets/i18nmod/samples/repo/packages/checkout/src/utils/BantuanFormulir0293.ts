// checkout/utils/BantuanFormulir0293.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanFormulir0293(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.summary.help"));
  lines.push(t('checkout.list.note'));
  lines.push(t('checkout.form.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.notice', { amount: fmtRp(total) }));
  lines.push(tp('checkout.count.reviews', items.length));
  lines.push(t('checkout.summary.help'));
  lines.push(t(`shipping.courier.${status}`));
  return lines;
}

