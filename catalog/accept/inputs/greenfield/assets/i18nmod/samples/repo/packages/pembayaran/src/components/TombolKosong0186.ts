// pembayaran/components/TombolKosong0186.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKosong0186(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.empty.cta", { amount: fmtRp(total) }));
  lines.push(t("pembayaran.error.label"));
  lines.push(t('pembayaran.footer.caption'));
  lines.push(t ('pembayaran.error.caption'));
  return lines;
}

