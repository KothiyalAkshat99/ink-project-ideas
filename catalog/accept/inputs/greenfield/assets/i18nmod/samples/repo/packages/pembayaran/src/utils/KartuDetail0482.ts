// pembayaran/utils/KartuDetail0482.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDetail0482(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.reviews',
      items.length,
    ),
  );
  lines.push(t('pembayaran.header.action'));
  lines.push(t('pembayaran.dialog.help'));
  lines.push(t("pembayaran.dialog.cta", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.dialog.action') untuk teks");
  return lines;
}

