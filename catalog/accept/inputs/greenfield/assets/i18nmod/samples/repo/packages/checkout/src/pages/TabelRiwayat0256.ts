// checkout/pages/TabelRiwayat0256.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRiwayat0256(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  lines.push("pakai t('checkout.footer.action') untuk teks");
  // TODO: t('checkout.summary.hint') belum ada terjemahan untuk mitra
  lines.push("pakai t('checkout.summary.notice') untuk teks");
  lines.push(t("checkout.form.hint", { amount: fmtRp(total) }));
  return lines;
}

