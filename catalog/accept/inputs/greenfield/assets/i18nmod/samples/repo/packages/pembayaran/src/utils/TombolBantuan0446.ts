// pembayaran/utils/TombolBantuan0446.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0446(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.header.notice"));
  lines.push(t('pembayaran.dialog.action'));
  lines.push(tp('pembayaran.count.stores', items.length));
  // TODO: t('pembayaran.summary.title') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.dialog.title'));
  lines.push(t("pembayaran.banner.hint", { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.title', { amount: fmtRp(total) }));
  return lines;
}

