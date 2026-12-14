// pembayaran/pages/CatatanStatus0055.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanStatus0055(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.banner.notice') untuk teks");
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(t('pembayaran.header.note', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.header.note') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.summary.caption'));
  lines.push("pakai t('pembayaran.error.cta') untuk teks");
  return lines;
}

