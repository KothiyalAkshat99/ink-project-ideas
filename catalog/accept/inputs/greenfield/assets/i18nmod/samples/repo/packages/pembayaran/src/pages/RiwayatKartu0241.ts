// pembayaran/pages/RiwayatKartu0241.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKartu0241(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.action', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.summary.label') untuk teks");
  lines.push(t('pembayaran.summary.notice'));
  lines.push(t("pembayaran.footer.caption", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.footer.caption', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.header.label", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.label'));
  return lines;
}

