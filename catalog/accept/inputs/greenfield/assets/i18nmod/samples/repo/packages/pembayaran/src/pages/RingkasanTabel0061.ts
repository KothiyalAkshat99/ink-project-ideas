// pembayaran/pages/RingkasanTabel0061.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0061(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.empty.title'));
  // TODO: t('pembayaran.banner.cta') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.form.action"));
  lines.push(t('pembayaran.banner.action', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.subtitle'));
  lines.push(t('pembayaran.dialog.label'));
  return lines;
}

