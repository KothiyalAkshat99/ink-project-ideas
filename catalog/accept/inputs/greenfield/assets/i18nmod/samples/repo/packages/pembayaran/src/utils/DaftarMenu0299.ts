// pembayaran/utils/DaftarMenu0299.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarMenu0299(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.help'));
  lines.push(t('pembayaran.header.title', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.empty.help"));
  lines.push(t("pembayaran.banner.title"));
  lines.push(t('pembayaran.empty.cta'));
  return lines;
}

