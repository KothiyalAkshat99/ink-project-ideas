// checkout/components/RingkasanPilihan0048.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPilihan0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.empty.subtitle') untuk teks");
  lines.push(t('checkout.summary.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.label'));
  lines.push(t('checkout.empty.title'));
  lines.push(t('checkout.form.label'));
  return lines;
}

