// checkout/components/FormulirBanner0105.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBanner0105(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.summary.caption') untuk teks");
  lines.push(t('checkout.empty.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.footer.subtitle'));
  lines.push(t('checkout.detail.title'));
  lines.push(t('checkout.summary.note', { amount: fmtRp(total) }));
  return lines;
}

