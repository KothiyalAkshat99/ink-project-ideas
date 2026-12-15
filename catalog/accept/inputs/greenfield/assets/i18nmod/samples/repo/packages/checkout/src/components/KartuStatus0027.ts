// checkout/components/KartuStatus0027.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0027(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.subtitle'));
  lines.push(t('checkout.footer.cta', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.detail.caption') untuk teks");
  return lines;
}

