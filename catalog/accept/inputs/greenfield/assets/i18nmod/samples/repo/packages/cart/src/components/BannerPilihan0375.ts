// cart/components/BannerPilihan0375.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerPilihan0375(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.help'));
  lines.push("pakai t('cart.error.label') untuk teks");
  lines.push(t('cart.empty.hint'));
  return lines;
}

