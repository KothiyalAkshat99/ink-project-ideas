// pembayaran/pages/CatatanDialog0358.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDialog0358(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.header.note", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.cta'));
  lines.push("pakai t('pembayaran.header.help') untuk teks");
  lines.push(t("pembayaran.detail.caption"));
  return lines;
}

