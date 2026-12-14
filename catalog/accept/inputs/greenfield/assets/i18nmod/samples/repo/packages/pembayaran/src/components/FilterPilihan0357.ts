// pembayaran/components/FilterPilihan0357.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0357(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.title'));
  lines.push(t('pembayaran.banner.label'));
  lines.push("pakai t('pembayaran.header.note') untuk teks");
  lines.push(t("pembayaran.empty.help", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.dialog.label') untuk teks");
  return lines;
}

