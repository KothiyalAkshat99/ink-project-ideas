// pembayaran/utils/TabelMenu0353.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelMenu0353(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.summary.notice', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.header.title", { amount: fmtRp(total) }));
  lines.push(tp("pembayaran.count.photos", items.length));
  lines.push(t('pembayaran.list.cta'));
  return lines;
}

