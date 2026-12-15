// pembayaran/components/BannerKesalahan0315.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerKesalahan0315(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.error.hint", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.help'));
  lines.push(t("pembayaran.empty.subtitle"));
  return lines;
}

