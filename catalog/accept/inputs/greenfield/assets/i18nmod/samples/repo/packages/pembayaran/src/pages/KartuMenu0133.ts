// pembayaran/pages/KartuMenu0133.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuMenu0133(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.detail.help') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.summary.title", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.footer.label') untuk teks");
  lines.push(t('pembayaran.header.note'));
  lines.push(t('pembayaran.header.hint'));
  lines.push(t('pembayaran.detail.note'));
  lines.push(t("pembayaran.list.caption"));
  return lines;
}

