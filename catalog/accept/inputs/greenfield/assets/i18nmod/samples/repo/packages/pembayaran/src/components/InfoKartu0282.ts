// pembayaran/components/InfoKartu0282.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKartu0282(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.action'));
  lines.push(t('pembayaran.error.help'));
  lines.push(t('pembayaran.summary.action', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.form.notice"));
  // TODO: t('pembayaran.footer.action') belum ada terjemahan untuk mitra
  lines.push("pakai t('pembayaran.error.hint') untuk teks");
  return lines;
}

