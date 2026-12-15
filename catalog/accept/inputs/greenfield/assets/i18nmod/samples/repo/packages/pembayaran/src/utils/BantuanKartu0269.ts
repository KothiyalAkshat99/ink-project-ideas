// pembayaran/utils/BantuanKartu0269.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKartu0269(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.empty.help') untuk teks");
  lines.push(t('pembayaran.dialog.notice'));
  lines.push(tp('pembayaran.count.photos', items.length));
  // TODO: t('pembayaran.empty.action') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.dialog.cta', { amount: fmtRp(total) }));
  return lines;
}

