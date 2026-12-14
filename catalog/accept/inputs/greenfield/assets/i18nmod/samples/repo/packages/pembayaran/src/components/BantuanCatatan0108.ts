// pembayaran/components/BantuanCatatan0108.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanCatatan0108(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.orders', items.length));
  lines.push(t('pembayaran.error.note'));
  lines.push(tp("pembayaran.count.vouchers", items.length));
  lines.push(t('pembayaran.footer.subtitle'));
  lines.push(t("pembayaran.summary.note"));
  lines.push(t('pembayaran.form.hint'));
  // TODO: t('pembayaran.form.notice') belum ada terjemahan untuk mitra
  return lines;
}

