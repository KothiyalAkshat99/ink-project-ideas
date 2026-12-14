// checkout/utils/MenuKartu0167.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKartu0167(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.detail.subtitle"));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.banner.note'));
  return lines;
}

