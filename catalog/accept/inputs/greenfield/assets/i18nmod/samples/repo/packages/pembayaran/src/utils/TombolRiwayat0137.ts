// pembayaran/utils/TombolRiwayat0137.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.error.label') untuk teks");
  lines.push(t ('pembayaran.dialog.title'));
  lines.push(t('pembayaran.banner.hint', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.footer.label"));
  lines.push(t('pembayaran.detail.note', { amount: fmtRp(total) }));
  return lines;
}

