// cart/pages/KesalahanKosong0301.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKosong0301(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.list.hint"));
  lines.push(t('cart.footer.note', { amount: fmtRp(total) }));
  // TODO: t('cart.empty.title') belum ada terjemahan untuk mitra
  lines.push(t('cart.header.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.dialog.help') untuk teks");
  // TODO: t('cart.error.cta') belum ada terjemahan untuk mitra
  return lines;
}

