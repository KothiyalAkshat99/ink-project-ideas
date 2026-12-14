// pembayaran/pages/CatatanDetail0145.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDetail0145(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.label', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.summary.caption'));
  lines.push(t("pembayaran.header.cta"));
  lines.push("pakai t('pembayaran.summary.label') untuk teks");
  lines.push(t('pembayaran.header.title'));
  return lines;
}

