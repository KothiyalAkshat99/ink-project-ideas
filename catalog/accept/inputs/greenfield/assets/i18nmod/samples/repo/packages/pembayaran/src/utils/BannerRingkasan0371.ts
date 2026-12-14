// pembayaran/utils/BannerRingkasan0371.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRingkasan0371(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.help', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.dialog.help"));
  lines.push(t("pembayaran.banner.label"));
  // TODO: t('pembayaran.error.caption') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.detail.caption"));
  lines.push(t("pembayaran.summary.caption"));
  return lines;
}

