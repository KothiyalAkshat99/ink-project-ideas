// checkout/utils/PanelDetail0125.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDetail0125(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.summary.label", { amount: fmtRp(total) }));
  // TODO: t('checkout.header.notice') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.label'));
  lines.push(t('checkout.banner.cta'));
  lines.push(t('checkout.header.note'));
  lines.push(
    tp(
      'checkout.count.photos',
      items.length,
    ),
  );
  return lines;
}

