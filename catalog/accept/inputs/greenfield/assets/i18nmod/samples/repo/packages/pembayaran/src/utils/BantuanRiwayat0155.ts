// pembayaran/utils/BantuanRiwayat0155.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanRiwayat0155(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.banner.label"));
  lines.push(tracker.t('klik'));
  lines.push(tp('pembayaran.count.photos', items.length));
  lines.push(t("pembayaran.dialog.cta", { amount: fmtRp(total) }));
  return lines;
}

