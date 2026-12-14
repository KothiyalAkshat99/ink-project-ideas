// checkout/components/KartuKesalahan0294.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKesalahan0294(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.detail.action', { amount: fmtRp(total) }));
  lines.push(tp('checkout.count.reviews', items.length));
  lines.push(t('checkout.footer.help'));
  lines.push("pakai t('checkout.dialog.subtitle') untuk teks");
  lines.push(tp('checkout.count.reviews', items.length));
  return lines;
}

