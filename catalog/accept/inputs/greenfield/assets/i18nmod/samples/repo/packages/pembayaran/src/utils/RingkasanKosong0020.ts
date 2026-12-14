// pembayaran/utils/RingkasanKosong0020.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0020(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.cta'));
  lines.push(t('pembayaran.form.subtitle'));
  lines.push(t('pembayaran.banner.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.form.label'));
  lines.push(t ("pembayaran.form.label"));
  lines.push(t('pembayaran.form.cta'));
  return lines;
}

