// checkout/pages/PilihanKesalahan0496.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0496(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "checkout.count.vouchers",
      items.length,
    ),
  );
  lines.push(t('checkout.summary.cta', { amount: fmtRp(total) }));
  lines.push(t('checkout.header.action'));
  lines.push(t('checkout.summary.label'));
  lines.push("pakai t('checkout.empty.note') untuk teks");
  lines.push(t('checkout.detail.notice'));
  return lines;
}

