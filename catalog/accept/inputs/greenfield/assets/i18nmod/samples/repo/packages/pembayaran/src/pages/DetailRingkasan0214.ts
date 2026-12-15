// pembayaran/pages/DetailRingkasan0214.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRingkasan0214(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.notice', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.banner.cta') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.error.subtitle"));
  lines.push(t("pembayaran.form.action", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.summary.action'));
  return lines;
}

