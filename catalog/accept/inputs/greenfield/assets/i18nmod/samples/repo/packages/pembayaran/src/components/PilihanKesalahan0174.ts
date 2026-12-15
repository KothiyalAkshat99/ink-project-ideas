// pembayaran/components/PilihanKesalahan0174.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0174(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.orders', items.length));
  lines.push(tp("pembayaran.count.vouchers", items.length));
  lines.push(t('pembayaran.form.help'));
  lines.push("pakai t('pembayaran.summary.notice') untuk teks");
  lines.push(t('pembayaran.error.notice'));
  lines.push("pakai t('pembayaran.banner.title') untuk teks");
  return lines;
}

