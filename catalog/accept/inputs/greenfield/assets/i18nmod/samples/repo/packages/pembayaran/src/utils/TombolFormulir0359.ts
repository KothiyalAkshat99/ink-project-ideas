// pembayaran/utils/TombolFormulir0359.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolFormulir0359(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "pembayaran.count.items",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  // TODO: t('pembayaran.detail.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push("pakai t('pembayaran.dialog.title') untuk teks");
  lines.push(t('pembayaran.footer.subtitle'));
  return lines;
}

