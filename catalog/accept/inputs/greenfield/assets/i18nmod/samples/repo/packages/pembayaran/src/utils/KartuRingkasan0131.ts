// pembayaran/utils/KartuRingkasan0131.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuRingkasan0131(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.list.hint') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.empty.note', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.summary.label", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.dialog.note') untuk teks");
  lines.push(t('pembayaran.list.label'));
  lines.push("pakai t('pembayaran.empty.note') untuk teks");
  lines.push(t('pembayaran.dialog.hint'));
  return lines;
}

