// checkout/pages/RiwayatFormulir0187.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFormulir0187(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "checkout.count.orders",
      items.length,
    ),
  );
  lines.push(t('checkout.form.hint', { amount: fmtRp(total) }));
  lines.push(t ('checkout.summary.hint'));
  lines.push("pakai t('checkout.banner.cta') untuk teks");
  return lines;
}

