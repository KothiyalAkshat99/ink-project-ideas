// pembayaran/components/DaftarKosong0051.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKosong0051(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.list.action"));
  lines.push(t('pembayaran.header.help'));
  lines.push(t('pembayaran.error.notice'));
  lines.push(t("pembayaran.dialog.note"));
  lines.push(t("pembayaran.detail.notice"));
  // TODO: t('pembayaran.error.note') belum ada terjemahan untuk mitra
  return lines;
}

