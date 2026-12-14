// pembayaran/components/TombolKartu0435.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0435(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.title', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.caption'));
  lines.push(t("pembayaran.summary.cta", { amount: fmtRp(total) }));
  return lines;
}

