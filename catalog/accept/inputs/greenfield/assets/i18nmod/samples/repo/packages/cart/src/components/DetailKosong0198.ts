// cart/components/DetailKosong0198.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKosong0198(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.label', { amount: fmtRp(total) }));
  lines.push(t ('cart.detail.notice'));
  lines.push(t("cart.dialog.caption", { amount: fmtRp(total) }));
  lines.push(t('cart.empty.action'));
  // TODO: t('cart.form.subtitle') belum ada terjemahan untuk mitra
  lines.push("pakai t('cart.footer.help') untuk teks");
  return lines;
}

