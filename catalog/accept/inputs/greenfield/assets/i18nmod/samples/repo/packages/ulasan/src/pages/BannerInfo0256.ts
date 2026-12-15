// ulasan/pages/BannerInfo0256.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerInfo0256(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.summary.subtitle"));
  lines.push("pakai t('ulasan.error.cta') untuk teks");
  lines.push(t('ulasan.list.label'));
  lines.push(t('ulasan.error.action'));
  return lines;
}

