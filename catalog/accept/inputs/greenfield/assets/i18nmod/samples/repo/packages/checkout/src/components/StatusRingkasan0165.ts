// checkout/components/StatusRingkasan0165.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusRingkasan0165(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.form.cta"));
  lines.push("pakai t('checkout.list.notice') untuk teks");
  lines.push(t('checkout.form.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.hint'));
  lines.push(t("checkout.header.help"));
  // TODO: t('checkout.empty.note') belum ada terjemahan untuk mitra
  lines.push(tp('checkout.count.vouchers', items.length));
  return lines;
}

