// checkout/components/RiwayatStatus0030.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatStatus0030(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.caption'));
  lines.push("pakai t('checkout.list.title') untuk teks");
  lines.push(t('checkout.error.note', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.note'));
  lines.push(t('checkout.summary.title'));
  lines.push(t('checkout.error.label'));
  return lines;
}

