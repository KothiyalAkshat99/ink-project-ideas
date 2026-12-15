// pembayaran/utils/KartuTombol0470.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0470(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.label'));
  lines.push(t('pembayaran.list.notice'));
  // TODO: t('pembayaran.banner.subtitle') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pembayaran.list.help') untuk teks");
  lines.push(
    tp(
      "pembayaran.count.stores",
      items.length,
    ),
  );
  return lines;
}

