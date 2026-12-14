// pembayaran/components/KartuTabel0216.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTabel0216(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('pembayaran.header.label') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.header.note', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.banner.action') untuk teks");
  lines.push(t ('pembayaran.header.action'));
  lines.push(t('pembayaran.error.subtitle'));
  lines.push(t("pembayaran.form.action", { amount: fmtRp(total) }));
  return lines;
}

