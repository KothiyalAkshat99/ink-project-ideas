// pembayaran/pages/PilihanKesalahan0391.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKesalahan0391(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.title'));
  lines.push(tp('pembayaran.count.photos', items.length));
  // TODO: t('pembayaran.dialog.label') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t("pembayaran.footer.action"));
  lines.push(t('pembayaran.dialog.caption'));
  return lines;
}

