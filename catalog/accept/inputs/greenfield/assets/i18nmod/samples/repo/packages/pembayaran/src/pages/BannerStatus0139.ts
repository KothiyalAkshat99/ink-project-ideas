// pembayaran/pages/BannerStatus0139.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerStatus0139(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.header.help'));
  lines.push(t("pembayaran.empty.label"));
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('pembayaran.summary.cta'));
  return lines;
}

