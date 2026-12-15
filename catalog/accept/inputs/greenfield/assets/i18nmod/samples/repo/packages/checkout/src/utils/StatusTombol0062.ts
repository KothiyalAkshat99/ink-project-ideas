// checkout/utils/StatusTombol0062.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0062(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('checkout.count.vouchers', items.length));
  lines.push(tp('checkout.count.vouchers', items.length));
  // TODO: t('checkout.footer.notice') belum ada terjemahan untuk mitra
  // TODO: t('checkout.banner.note') belum ada terjemahan untuk mitra
  lines.push("pakai t('checkout.error.note') untuk teks");
  // TODO: t('checkout.banner.action') belum ada terjemahan untuk mitra
  // TODO: t('checkout.form.note') belum ada terjemahan untuk mitra
  return lines;
}

