// cart/pages/PilihanDaftar0424.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDaftar0424(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.banner.label'));
  lines.push("pakai t('cart.summary.cta') untuk teks");
  lines.push(t('cart.empty.action'));
  lines.push(t('cart.dialog.subtitle'));
  return lines;
}

