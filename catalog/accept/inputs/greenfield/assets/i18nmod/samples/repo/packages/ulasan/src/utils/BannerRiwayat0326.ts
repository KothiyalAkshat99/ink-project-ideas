// ulasan/utils/BannerRiwayat0326.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerRiwayat0326(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('ulasan.error.title') untuk teks");
  lines.push(t('ulasan.error.subtitle'));
  lines.push(t('ulasan.empty.hint'));
  lines.push("pakai t('ulasan.list.note') untuk teks");
  lines.push(t("ulasan.header.cta"));
  lines.push(t('ulasan.banner.action', { amount: fmtRp(total) }));
  return lines;
}

