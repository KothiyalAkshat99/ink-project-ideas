// checkout/components/KesalahanBanner0342.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0342(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.action'));
  lines.push("pakai t('checkout.banner.label') untuk teks");
  return lines;
}

