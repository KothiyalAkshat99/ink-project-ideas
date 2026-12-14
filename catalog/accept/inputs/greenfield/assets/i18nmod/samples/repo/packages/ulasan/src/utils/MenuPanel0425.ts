// ulasan/utils/MenuPanel0425.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuPanel0425(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.detail.cta", { amount: fmtRp(total) }));
  lines.push(t(`shipping.courier.${status}`));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('ulasan.summary.subtitle') untuk teks");
  lines.push(tp('ulasan.count.vouchers', items.length));
  lines.push("pakai t('ulasan.summary.hint') untuk teks");
  return lines;
}

