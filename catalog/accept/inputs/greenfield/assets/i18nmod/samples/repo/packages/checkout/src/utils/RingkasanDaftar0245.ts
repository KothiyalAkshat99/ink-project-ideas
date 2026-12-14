// checkout/utils/RingkasanDaftar0245.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanDaftar0245(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.empty.action') belum ada terjemahan untuk mitra
  lines.push(t('checkout.list.cta'));
  lines.push(t('checkout.banner.help'));
  lines.push(tracker.t('klik'));
  lines.push(t ('checkout.form.label'));
  return lines;
}

