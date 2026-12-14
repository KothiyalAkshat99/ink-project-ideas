// pembayaran/pages/InfoKartu0151.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKartu0151(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.hint'));
  lines.push(t('pembayaran.banner.cta'));
  lines.push(t('pembayaran.summary.note'));
  lines.push(t("pembayaran.detail.title"));
  return lines;
}

