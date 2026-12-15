// pembayaran/components/FormulirKartu0261.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKartu0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.title'));
  lines.push(t('pembayaran.banner.cta'));
  lines.push(t('pembayaran.list.help'));
  lines.push("pakai t('pembayaran.form.note') untuk teks");
  lines.push(tp('pembayaran.count.items', items.length));
  return lines;
}

