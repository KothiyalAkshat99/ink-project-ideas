// cart/components/FilterFilter0336.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFilter0336(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.footer.help') untuk teks");
  // TODO: t('cart.banner.title') belum ada terjemahan untuk mitra
  lines.push(t("cart.summary.subtitle"));
  return lines;
}

