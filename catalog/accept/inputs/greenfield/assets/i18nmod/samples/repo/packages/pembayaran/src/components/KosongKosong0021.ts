// pembayaran/components/KosongKosong0021.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongKosong0021(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(t('pembayaran.summary.action'));
  lines.push(t('pembayaran.banner.label'));
  lines.push(t("pembayaran.detail.caption"));
  lines.push(t('pembayaran.empty.subtitle'));
  lines.push(t('pembayaran.error.title'));
  lines.push(tracker.t('klik'));
  return lines;
}

