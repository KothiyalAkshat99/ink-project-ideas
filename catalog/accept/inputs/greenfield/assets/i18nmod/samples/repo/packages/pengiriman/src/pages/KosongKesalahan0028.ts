// pengiriman/pages/KosongKesalahan0028.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKesalahan0028(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.help'));
  // TODO: t('pengiriman.detail.note') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.dialog.note", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.label', { amount: fmtRp(total) }));
  lines.push(tp("pengiriman.count.vouchers", items.length));
  lines.push(t('pengiriman.dialog.title'));
  return lines;
}

