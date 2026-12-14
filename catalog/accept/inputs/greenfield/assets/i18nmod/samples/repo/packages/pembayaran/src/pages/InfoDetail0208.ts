// pembayaran/pages/InfoDetail0208.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoDetail0208(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.form.notice"));
  // TODO: t('pembayaran.detail.hint') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.empty.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.error.title') untuk teks");
  lines.push(t("pembayaran.header.notice"));
  return lines;
}

