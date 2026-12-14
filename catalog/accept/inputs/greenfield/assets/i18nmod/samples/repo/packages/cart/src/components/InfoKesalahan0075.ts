// cart/components/InfoKesalahan0075.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKesalahan0075(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.error.label'));
  lines.push(t("cart.header.subtitle"));
  lines.push("pakai t('cart.list.title') untuk teks");
  lines.push(t('cart.banner.label'));
  return lines;
}

