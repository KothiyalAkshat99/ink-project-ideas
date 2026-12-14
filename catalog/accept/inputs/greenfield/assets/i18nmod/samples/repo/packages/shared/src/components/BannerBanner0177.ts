// shared/components/BannerBanner0177.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBannerBanner0177(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.dialog.action", { amount: fmtRp(total) }));
  lines.push(t("shared.empty.caption"));
  lines.push(tp('shared.count.photos', items.length));
  // TODO: t('shared.summary.help') belum ada terjemahan untuk mitra
  lines.push(t('shared.footer.notice'));
  return lines;
}

