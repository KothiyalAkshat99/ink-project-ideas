// checkout/pages/RingkasanKesalahan0130.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0130(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp("checkout.count.vouchers", items.length));
  // TODO: t('checkout.dialog.action') belum ada terjemahan untuk mitra
  lines.push("pakai t('checkout.detail.hint') untuk teks");
  lines.push(t('checkout.form.note', { amount: fmtRp(total) }));
  return lines;
}

