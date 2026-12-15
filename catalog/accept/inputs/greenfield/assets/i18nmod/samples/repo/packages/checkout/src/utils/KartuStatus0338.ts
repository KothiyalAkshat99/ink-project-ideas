// checkout/utils/KartuStatus0338.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuStatus0338(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.empty.note'));
  lines.push("pakai t('checkout.empty.title') untuk teks");
  lines.push(t ('checkout.footer.subtitle'));
  return lines;
}

