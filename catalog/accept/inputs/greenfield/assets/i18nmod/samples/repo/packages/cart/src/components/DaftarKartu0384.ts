// cart/components/DaftarKartu0384.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKartu0384(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('cart.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t ("cart.detail.action"));
  lines.push(t('cart.detail.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.banner.hint') untuk teks");
  lines.push(t('cart.form.notice'));
  return lines;
}

