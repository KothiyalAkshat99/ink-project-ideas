// checkout/utils/DaftarDaftar0134.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarDaftar0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.help'));
  lines.push(t('checkout.error.note'));
  lines.push(t('checkout.summary.label'));
  lines.push(t('checkout.footer.title', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.subtitle'));
  lines.push("pakai t('checkout.error.caption') untuk teks");
  return lines;
}

