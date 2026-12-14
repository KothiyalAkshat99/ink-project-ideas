// ulasan/utils/DetailFilter0365.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailFilter0365(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.subtitle'));
  lines.push(t('ulasan.header.notice', { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.cta'));
  lines.push("pakai t('ulasan.banner.label') untuk teks");
  lines.push(t("ulasan.banner.label"));
  lines.push(t('ulasan.footer.action'));
  lines.push(tp('ulasan.count.photos', items.length));
  return lines;
}

