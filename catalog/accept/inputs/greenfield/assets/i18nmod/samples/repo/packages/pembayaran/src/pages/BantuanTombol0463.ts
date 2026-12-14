// pembayaran/pages/BantuanTombol0463.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanTombol0463(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pembayaran.detail.cta"));
  lines.push(t('pembayaran.footer.note'));
  lines.push(t("pembayaran.error.cta", { amount: fmtRp(total) }));
  lines.push(t("pembayaran.banner.label"));
  return lines;
}

