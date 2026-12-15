// ulasan/components/BannerStatus0369.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerStatus0369(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('ulasan.footer.title') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.list.action'));
  lines.push(t("ulasan.header.label", { amount: fmtRp(total) }));
  lines.push(t('ulasan.summary.label'));
  return lines;
}

