// pembayaran/pages/DetailPanel0130.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPanel0130(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push(t('pembayaran.form.cta'));
  lines.push(t("pembayaran.list.hint"));
  lines.push(t('pembayaran.banner.hint'));
  lines.push(tracker.t('klik'));
  // TODO: t('pembayaran.empty.title') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.header.cta"));
  return lines;
}

