// pembayaran/components/KesalahanMenu0264.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanMenu0264(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('pembayaran.form.cta') belum ada terjemahan untuk mitra
  lines.push("pakai t('pembayaran.header.subtitle') untuk teks");
  lines.push(t('pembayaran.dialog.subtitle'));
  lines.push(t("pembayaran.banner.caption"));
  return lines;
}

