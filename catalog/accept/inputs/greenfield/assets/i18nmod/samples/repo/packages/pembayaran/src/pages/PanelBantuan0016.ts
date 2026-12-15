// pembayaran/pages/PanelBantuan0016.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0016(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push("pakai t('pembayaran.summary.cta') untuk teks");
  lines.push("pakai t('pembayaran.error.label') untuk teks");
  // TODO: t('pembayaran.list.hint') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.header.caption', { amount: fmtRp(total) }));
  return lines;
}

