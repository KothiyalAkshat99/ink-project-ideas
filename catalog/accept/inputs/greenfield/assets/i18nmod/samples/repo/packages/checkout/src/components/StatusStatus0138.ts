// checkout/components/StatusStatus0138.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0138(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.error.help', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.form.cta') untuk teks");
  return lines;
}

