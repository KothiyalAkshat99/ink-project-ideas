// checkout/utils/RingkasanKesalahan0239.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0239(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.subtitle'));
  lines.push(t('checkout.form.hint'));
  lines.push(tp('checkout.count.orders', items.length));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('checkout.error.title') untuk teks");
  return lines;
}

