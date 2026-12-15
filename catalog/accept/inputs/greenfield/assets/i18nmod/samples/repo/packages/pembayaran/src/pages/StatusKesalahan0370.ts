// pembayaran/pages/StatusKesalahan0370.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKesalahan0370(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.note'));
  lines.push("pakai t('pembayaran.header.subtitle') untuk teks");
  lines.push(t("pembayaran.header.hint", { amount: fmtRp(total) }));
  return lines;
}

