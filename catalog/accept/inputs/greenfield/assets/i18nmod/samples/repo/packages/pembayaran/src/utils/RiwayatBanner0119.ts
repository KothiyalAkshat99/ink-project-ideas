// pembayaran/utils/RiwayatBanner0119.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatBanner0119(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.hint'));
  lines.push(t("pembayaran.footer.cta", { amount: fmtRp(total) }));
  // TODO: t('pembayaran.detail.label') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.form.title'));
  return lines;
}

