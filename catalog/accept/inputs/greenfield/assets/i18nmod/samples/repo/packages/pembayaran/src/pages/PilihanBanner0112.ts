// pembayaran/pages/PilihanBanner0112.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0112(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.empty.note') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.empty.title'));
  lines.push(t('pembayaran.empty.help'));
  lines.push(t("pembayaran.banner.hint"));
  lines.push(t(`order.status.${status}`));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.banner.notice'));
  return lines;
}

