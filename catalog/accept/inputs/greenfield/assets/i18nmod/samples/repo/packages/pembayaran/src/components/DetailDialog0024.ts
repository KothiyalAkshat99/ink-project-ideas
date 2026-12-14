// pembayaran/components/DetailDialog0024.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDialog0024(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.cta'));
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t("pembayaran.error.note"));
  lines.push(t('pembayaran.form.cta'));
  lines.push(t("pembayaran.error.subtitle", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.form.cta') untuk teks");
  return lines;
}

