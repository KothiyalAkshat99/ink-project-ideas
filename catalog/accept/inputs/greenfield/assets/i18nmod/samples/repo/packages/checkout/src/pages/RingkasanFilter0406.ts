// checkout/pages/RingkasanFilter0406.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFilter0406(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.error.help'));
  lines.push(t ('checkout.empty.help'));
  lines.push(t('checkout.detail.subtitle'));
  lines.push(t("checkout.empty.notice"));
  lines.push(t('checkout.banner.help'));
  lines.push(t ('checkout.error.note'));
  lines.push(tracker.t('klik'));
  return lines;
}

