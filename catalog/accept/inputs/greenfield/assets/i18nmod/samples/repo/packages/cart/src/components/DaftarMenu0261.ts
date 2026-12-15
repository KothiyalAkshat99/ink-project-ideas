// cart/components/DaftarMenu0261.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarMenu0261(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.form.cta'));
  lines.push("pakai t('cart.header.subtitle') untuk teks");
  lines.push(tp('cart.count.photos', items.length));
  lines.push(t("cart.header.label"));
  // TODO: t('cart.form.note') belum ada terjemahan untuk mitra
  lines.push(t('cart.error.notice', { amount: fmtRp(total) }));
  lines.push(t("cart.header.caption"));
  return lines;
}

