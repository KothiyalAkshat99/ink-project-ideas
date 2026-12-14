// pembayaran/components/DetailCatatan0225.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0225(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.header.caption"));
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("pembayaran.empty.hint"));
  lines.push(t('pembayaran.list.action'));
  // TODO: t('pembayaran.header.help') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.list.notice'));
  return lines;
}

