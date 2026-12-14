// pembayaran/components/BantuanKosong0171.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKosong0171(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.header.label') belum ada terjemahan untuk mitra
  lines.push(t ('pembayaran.detail.notice'));
  // TODO: t('pembayaran.list.action') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'pembayaran.count.reviews',
      items.length,
    ),
  );
  lines.push("pakai t('pembayaran.form.subtitle') untuk teks");
  return lines;
}

