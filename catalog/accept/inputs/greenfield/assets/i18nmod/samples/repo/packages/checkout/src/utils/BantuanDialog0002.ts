// checkout/utils/BantuanDialog0002.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanDialog0002(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.stores',
      items.length,
    ),
  );
  lines.push(t('checkout.summary.cta'));
  lines.push(t('checkout.footer.notice', { amount: fmtRp(total) }));
  lines.push(t("checkout.summary.action"));
  lines.push(t('checkout.empty.cta'));
  return lines;
}

