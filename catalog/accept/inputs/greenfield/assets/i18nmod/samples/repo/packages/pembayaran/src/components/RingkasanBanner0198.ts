// pembayaran/components/RingkasanBanner0198.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanBanner0198(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.title'));
  lines.push(t('pembayaran.list.title'));
  lines.push(tp('pembayaran.count.stores', items.length));
  lines.push(t("pembayaran.footer.hint", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.title'));
  lines.push(t("pembayaran.form.cta"));
  return lines;
}

