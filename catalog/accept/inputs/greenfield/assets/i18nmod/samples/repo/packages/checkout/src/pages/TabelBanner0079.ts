// checkout/pages/TabelBanner0079.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBanner0079(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.banner.note') belum ada terjemahan untuk mitra
  // TODO: t('checkout.list.action') belum ada terjemahan untuk mitra
  lines.push(t("checkout.header.hint"));
  lines.push(t('checkout.header.caption'));
  lines.push(tracker.t('klik'));
  lines.push(tp('checkout.count.photos', items.length));
  return lines;
}

